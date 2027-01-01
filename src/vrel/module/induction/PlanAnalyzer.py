from vrel.core.Solver import Solver
from vrel.core.functions.are_equal import are_equal
from vrel.core.functions.terms import bind_variables
from vrel.core.functions.unification import unification
from vrel.core.functions.variables import generate_constants, ids_to_variables, reify_variable
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.InductionRule import InductionRule
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Premises import Premises
from vrel.entity.Variable import Variable
from vrel.interface.SomeModule import SomeModule
from vrel.module.induction.ConflictNode import ConflictNode
from vrel.module.induction.EventNode import EventNode
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.GoalNode import FULFILLED, GoalNode
from vrel.module.induction.Inference import Inference
from vrel.module.induction.PlanNode import FAILED, PlanNode
from vrel.module.induction.Prediction import Prediction
from vrel.module.induction.clause_check import can_be_identical
from vrel.module.induction.find_event import find_event
from vrel.module.transform.query import make_query
from vrel.processor.semantic_composer.helper.VariableGenerator import VariableGenerator


# in a rule, `plan()` means: there is a plan, but it's not known which one
def is_unknown_plan(plan: list[Atom]) -> bool:
    return plan[0].predicate == "plan" and len(plan[0].arguments) == 0


# a subject is a goal, a plan, or an event (which includes states)
def get_kind(atom: Atom) -> str:
    return atom.predicate if atom.predicate in ["goal", "plan"] else "event"


# a goal or plan explains the purpose of something; an event or state explains its cause
def is_purpose(rule: InductionRule) -> bool:
    return rule.consequent[0].predicate in ["goal", "plan"]


# `fail(pass(...))` explains an event by the failure of a goal
def is_failure(rule: InductionRule) -> bool:
    return rule.consequent[0].predicate == "fail"


# Based on MicroPAM (see https://github.com/garfix/micropam)
class PlanAnalyzer:

    # the modules with the facts of the story; they are not used if only some facts are considered
    fact_modules: list[SomeModule]
    nodes: list[ExplanationNode]
    known_facts: list[list[Atom]]
    variable_generator: VariableGenerator
    dialog: list[Atom]

    def __init__(self, fact_modules: list[SomeModule]):
        self.fact_modules = fact_modules
        self.known_facts = []
        self.nodes = []
        self.variable_generator = VariableGenerator("PA")
        self.dialog = []

    # explains the events of a sentence, one by one, and returns the reading that was chosen: reading(atoms, identities)
    def analyze(self, readings: list[Atom], rules: list[InductionRule], context: ExecutionContext) -> Atom:
        earlier_dialog = self.dialog

        for i in range(len(readings[0].arguments[0])):
            reading, steps = self.choose_reading(readings, i, earlier_dialog, rules, context)
            self.record(self.get_events(reading)[i : i + 1], steps, context)

            # from now on, only consider the readings that agree with this choice
            events = self.get_events(reading)[: i + 1]
            readings = [other for other in readings if self.get_events(other)[: i + 1] == events]

        self.dialog = earlier_dialog + make_query(self.get_events(readings[0]))
        return readings[0]

    # the first reading in which the event can be explained; if there isn't any: the first reading
    def choose_reading(
        self,
        readings: list[Atom],
        event_index: int,
        earlier_dialog: list[Atom],
        rules: list[InductionRule],
        context: ExecutionContext,
    ) -> tuple[Atom, list[Inference | Prediction] | None]:

        for reading in readings:
            events = self.get_events(reading)
            self.dialog = earlier_dialog + make_query(events)
            steps = self.find_explanation([events[event_index]], [], rules, context)
            if steps is not None:
                return reading, steps

        self.dialog = earlier_dialog + make_query(self.get_events(readings[0]))
        return readings[0], None

    def get_events(self, reading: Atom) -> list[Atom]:
        return reading.arguments[0]

    # records the event, and the steps that explain it, if there are any
    def record(self, sentence: list[Atom], steps: list[Inference | Prediction] | None, context: ExecutionContext):
        self.known_facts.append(sentence)

        if steps is not None:
            for step in steps:
                if isinstance(step, Inference):
                    self.record_inference(step, context)
                else:
                    self.record_prediction(step, context)
            self.store_outcomes(sentence, context)

        self.store_conflicts(context)

    # extends the steps, that lead from the event to the subject, to a complete explanation; None: there isn't any
    # this is just a search: the results are recorded when the explanation is complete
    def find_explanation(
        self,
        subject: list[Atom],
        steps: list[Inference],
        rules: list[InductionRule],
        context: ExecutionContext,
    ) -> list[Inference | Prediction] | None:

        matches = self.find_matching_rules(subject, rules, context)

        prediction = self.predict(subject, matches, context)
        if prediction is not None:
            return steps + [prediction]

        # use each rule only once, to avoid endless explanations
        used_rules = [step.rule for step in steps]

        # specific rules are placed below general ones, so start with the last one
        for rule, binding in reversed(matches):
            if rule in used_rules:
                continue

            inference = self.infer(subject, rule, binding, rules, context)

            # an expected plan is already part of an explanation
            if inference.expected_plan is not None:
                return steps + [inference]

            explanation = self.find_explanation(inference.explanation, steps + [inference], rules, context)
            if explanation is not None:
                return explanation

        # a theme needs no explanation
        if self.is_theme(subject, context):
            return steps

        return None

    # X => B, or X => plan => B, for a known B: X was predicted
    # `matches` are the rules that apply to X, with their bindings
    def predict(
        self, subject: list[Atom], matches: list[tuple[InductionRule, dict]], context: ExecutionContext
    ) -> Prediction | None:

        for rule, subject_binding in matches:
            # an event is most likely a reaction to the latest fact
            for fact in reversed(self.known_facts):
                prediction = self.predict_from_fact(subject, subject_binding, rule, fact, context)
                if prediction is not None:
                    return prediction

        return None

    def predict_from_fact(
        self,
        subject: list[Atom],
        subject_binding: dict,
        rule: InductionRule,
        fact: list[Atom],
        context: ExecutionContext,
    ) -> Prediction | None:

        consequent = rule.consequent
        if is_failure(rule):
            consequent = [Atom("goal", Variable("Holder"), *consequent[0].arguments)]
        fact_binding = self.find_match(consequent, make_query(fact), subject_binding, context)
        if fact_binding is None:
            return None

        node = self.find_node(fact)

        # a goal can only have failed if something that was needed for it has failed
        if is_failure(rule) and (node is None or not self.is_open(node) or not self.has_failure(node)):
            return None

        # what is only planned can't be the cause of anything
        if not is_purpose(rule) and node is not None and node.is_expected:
            return None

        # what is finished has no use for a new goal, plan or action; but it can still be the cause of one
        if is_purpose(rule) and node is not None and not self.is_open(node):
            return None

        if rule.plan is None:
            return Prediction(subject, rule, fact, None, None, [subject_binding, fact_binding])

        if node is None:
            return None

        plan = self.create_plan(rule, fact_binding | subject_binding, {})

        # does the subject fit in a plan for this goal?
        for plan_node in self.get_children(node, PlanNode):
            if self.is_open(plan_node):
                plan_binding = self.plan_match(plan_node, rule.plan, subject_binding, context)
                if plan_binding is not None:
                    return Prediction(
                        subject, rule, fact, plan, plan_node, [subject_binding, plan_binding, fact_binding]
                    )

        # it's a new plan for this goal
        return Prediction(subject, rule, fact, plan, None, [subject_binding, fact_binding])

    # a goal is finished when its outcome is known; a plan is finished when it has failed, or when its goal is finished
    def is_open(self, node: ExplanationNode) -> bool:
        if node.outcome is not None:
            return False
        if isinstance(node, PlanNode) and node.parent is not None:
            return self.is_open(node.parent)
        return True

    # the plan in the middle of a rule; None: not known which one
    def create_plan(self, rule: InductionRule, binding: dict, variable_map: dict) -> Atom | None:
        if is_unknown_plan(rule.plan):
            return None
        return generate_constants(bind_variables(rule.plan[0], binding), self.variable_generator, variable_map)

    # X => B, or X => plan => B, for a new B; `binding` is the match of the rule with X
    def infer(
        self,
        subject: list[Atom],
        rule: InductionRule,
        binding: dict,
        rules: list[InductionRule],
        context: ExecutionContext,
    ) -> Inference:
        variable_map = {}
        explanation = generate_constants(
            bind_variables(rule.consequent, binding), self.variable_generator, variable_map
        )

        plan = None
        if rule.plan is not None:
            plan = self.create_plan(rule, binding, variable_map)

        expected_plan, bindings = self.find_expected_plan(explanation, context)
        if expected_plan is None:
            expected_plan, bindings = self.find_unknown_plan(explanation, rules, context)

        return Inference(subject, rule, explanation, plan, expected_plan, bindings)

    def record_inference(self, step: Inference, context: ExecutionContext):
        self.known_facts.append(step.explanation)

        if step.expected_plan is not None:
            step.expected_plan.atom = step.explanation[0]

        node = self.add_node(step.subject)
        explanation = self.add_node(step.explanation)

        if step.rule.plan is None:
            self.link_explanation(step.rule, explanation, node)
        else:
            plan_node = self.add_expected_plan(step.plan, explanation)
            if step.rule.create_link:
                node.parent = plan_node
            else:
                explanation.origin = node

        self.store_identities(step.bindings, context)

    def record_prediction(self, step: Prediction, context: ExecutionContext):
        explanation = self.add_node(step.fact)
        node = self.add_node(step.subject)

        if is_failure(step.rule):
            self.store_failure(explanation)

        if step.rule.plan is None:
            self.link_explanation(step.rule, explanation, node)
        else:
            plan_node = step.plan_node
            if plan_node is None:
                plan_node = self.add_expected_plan(step.plan, explanation)
            elif plan_node.atom is None:
                # now it is known which plan it is
                plan_node.atom = step.plan
            if step.rule.create_link:
                node.parent = plan_node
            else:
                explanation.origin = node

        self.store_identities(step.bindings, context)

    def add_expected_plan(self, plan: Atom | None, goal: ExplanationNode) -> PlanNode:
        plan_node = PlanNode(len(self.nodes), plan)
        plan_node.parent = goal
        self.nodes.append(plan_node)
        return plan_node

    # the event carries out a plan: which goals, of any actor, does it fulfill, and which plans does it make fail?
    def store_outcomes(self, sentence: list[Atom], context: ExecutionContext):
        event = self.find_node(sentence)
        if event is None or not isinstance(event.parent, PlanNode):
            return

        plan = event.parent
        for goal in self.get_goals():
            if goal.outcome is None and self.has_effect(plan, goal.get_content(), context):
                goal.set_outcome(FULFILLED, plan)

        for failed_plan in self.find_failed_plans(plan, context):
            self.fail_plan(failed_plan, plan, context)

        # if the goals conflict, the resource that both plans need has been used
        for other_plan in self.get_open_plans():
            if self.has_conflict(plan.parent, other_plan.parent):
                # another plan for the same goal may not need the resource
                if len(self.find_shared_resources(plan, other_plan, context)) > 0:
                    self.fail_plan(other_plan, plan, context)

    # two goals conflict if their plans need the same resource for different uses, and there is not enough of it
    # a conflict is a fact, so it can be the cause of a new goal
    def store_conflicts(self, context: ExecutionContext):
        if not self.has_relation("needs", context) or not self.has_relation("short", context):
            return

        plans = self.get_open_plans()
        for i, plan1 in enumerate(plans):
            for plan2 in plans[i + 1 :]:
                goal1, goal2 = plan1.parent, plan2.parent
                if goal1 is goal2 or self.has_conflict(goal1, goal2):
                    continue
                for resource, owner in self.find_shared_resources(plan1, plan2, context):
                    atom = Atom("conflict", [goal1.atom], [goal2.atom], resource, owner)
                    self.nodes.append(ConflictNode(len(self.nodes), atom, goal1, goal2))
                    self.known_facts.append([atom])

    # the scarce resources that both plans need, for different uses, and their owners
    def find_shared_resources(self, plan1: PlanNode, plan2: PlanNode, context: ExecutionContext) -> list[list]:
        same_as_handler = context.model.get_same_as_handler()
        shared = []
        for resource1, owner1, use1 in self.find_scarce_resources(plan1, context):
            for resource2, owner2, use2 in self.find_scarce_resources(plan2, context):
                if (
                    resource1 == resource2
                    and are_equal(owner1, owner2, same_as_handler)
                    and not are_equal(use1, use2, same_as_handler)
                ):
                    shared.append([resource1, owner1])
        return shared

    # the rules `needs(plan, resource, owner, use)` and `short(resource, owner)` tell what a plan needs, that there is not enough of
    def find_scarce_resources(self, plan: PlanNode, context: ExecutionContext) -> list[list]:
        resource, owner, use = Variable("Resource"), Variable("Owner"), Variable("Use")
        query = [Atom("needs", plan.get_content(), resource, owner, use), Atom("short", resource, owner)]
        bindings = self.solve(query, self.dialog, context)
        return [[binding["Resource"], binding["Owner"], binding["Use"]] for binding in bindings]

    # the known plans for a goal, that can still be carried out
    def get_open_plans(self) -> list[PlanNode]:
        plans = []
        for node in self.nodes:
            if isinstance(node, PlanNode) and node.atom is not None and node.parent is not None:
                if self.is_open(node):
                    plans.append(node)
        return plans

    def get_conflicts(self) -> list[ConflictNode]:
        conflicts = []
        for node in self.nodes:
            if isinstance(node, ConflictNode):
                conflicts.append(node)
        return conflicts

    def has_conflict(self, goal1: GoalNode, goal2: GoalNode) -> bool:
        for conflict in self.get_conflicts():
            if (conflict.goal1 is goal1 and conflict.goal2 is goal2) or (
                conflict.goal1 is goal2 and conflict.goal2 is goal1
            ):
                return True
        return False

    # a plan fails because of another plan; if someone wanted to prevent it, that goal is fulfilled
    def fail_plan(self, failed_plan: PlanNode, plan: PlanNode, context: ExecutionContext):
        failed_plan.set_outcome(FAILED, plan)

        for goal in self.get_goals():
            state = goal.get_content()[0]
            if goal.outcome is None and state.predicate == "not":
                if self.is_same_plan(state.arguments[0], failed_plan.get_content(), context):
                    goal.set_outcome(FULFILLED, plan)

    def is_same_plan(self, action1: list[Atom], action2: list[Atom], context: ExecutionContext) -> bool:
        return self.find_identities(action1, action2, context) is not None

    # has a plan failed, for this goal or for a goal below it?
    def has_failure(self, node: ExplanationNode) -> bool:
        if node.outcome is not None:
            return node.outcome == FAILED
        for child in self.get_children(node, ExplanationNode):
            if self.has_failure(child):
                return True
        return False

    # a goal fails, together with everything below it that contributed to the failure
    # returns the plan that caused it
    def store_failure(self, node: ExplanationNode) -> ExplanationNode:
        if node.outcome is None:
            for child in self.get_children(node, ExplanationNode):
                if self.has_failure(child):
                    node.set_outcome(FAILED, self.store_failure(child))
        return node.outcome_plan

    # the rules `fail(plan1) :- plan(plan2)` tell which plans fail because of this plan
    def find_failed_plans(self, plan: PlanNode, context: ExecutionContext) -> list[PlanNode]:
        if not self.has_relation("fail", context):
            return []

        bindings = self.solve([Atom("fail", Variable("Plan"))], make_query([plan.atom]) + self.dialog, context)

        same_as_handler = context.model.get_same_as_handler()
        failed_plans = []
        for node in self.nodes:
            if isinstance(node, PlanNode) and node.atom is not None and self.is_open(node):
                for binding in bindings:
                    if unification(binding["Plan"], node.get_content(), {}, same_as_handler) is not None:
                        failed_plans.append(node)
                        break
        return failed_plans

    # a goal that needs no explanation
    def is_theme(self, subject: list[Atom], context: ExecutionContext) -> bool:
        if subject[0].predicate != "goal" or not self.has_relation("theme", context):
            return False

        theme = Atom("theme", subject[0].arguments[1])
        known = make_query(subject) + self.dialog
        return len(self.solve([theme], known, context)) > 0

    # what follows from these facts alone, without the rest of the story?
    def solve(self, query: list[Atom], facts: list[Atom], context: ExecutionContext) -> list[dict]:
        return Solver(context.model, premises=Premises(facts, self.fact_modules)).solve(query)

    def has_relation(self, predicate: str, context: ExecutionContext) -> bool:
        return len(context.model.find_relations(predicate)) > 0

    # can the state be deduced from the plan?
    def has_effect(self, plan: PlanNode, state: list[Atom], context: ExecutionContext) -> bool:
        for atom in state:
            # that something is not known to be the case, does not mean that the plan prevented it
            if atom.predicate == "not":
                return False
            if not self.has_relation(atom.predicate, context):
                return False

        return len(self.solve(state, make_query([plan.atom]), context)) > 0

    # the rules that apply to the subject, each with its binding
    def find_matching_rules(
        self, subject: list[Atom], rules: list[InductionRule], context: ExecutionContext
    ) -> list[tuple[InductionRule, dict]]:
        query = make_query(subject)

        matches = []
        for rule in rules:
            binding = self.match_antecedent(rule, query, context)
            if binding is not None:
                matches.append((rule, binding))
        return matches

    def match_antecedent(self, rule: InductionRule, subject: list[Atom], context: ExecutionContext) -> dict | None:
        # a rule for an event doesn't apply to a goal or plan, even if the event can be deduced from it; and vice versa
        if get_kind(subject[0]) != get_kind(rule.antecedent[0]):
            return None

        # the first atom is about the event itself, not about an embedded clause: "he asked if he would give it"
        for binding in self.solve(rule.antecedent[:1], subject[:1], context):
            # the other atoms are conditions; these may have been told anywhere in the story
            known = subject + self.dialog
            conditions = self.solve(bind_variables(rule.antecedent[1:], binding), known, context)
            if len(conditions) > 0:
                return binding | conditions[0]

        return None

    def plan_match(
        self, plan_node: PlanNode, rule_plan: list[Atom], subject_binding: dict, context: ExecutionContext
    ) -> dict | None:
        # an unknown plan can be any plan
        if plan_node.atom is None or is_unknown_plan(rule_plan):
            return {}

        return self.find_match(rule_plan, [plan_node.atom], subject_binding, context)

    # the first match in which the entities can be the same as the ones in the binding
    # a fact can match in several ways: in a conflict, each person is the opponent of the other
    def find_match(
        self, pattern: list[Atom], atoms: list[Atom], binding: dict, context: ExecutionContext
    ) -> dict | None:
        constants = self.without_ids(binding)
        for match_binding in self.solve(bind_variables(pattern, constants), atoms, context):
            if self.can_be_identical(binding, match_binding, context):
                return match_binding
        return None

    # it is not known yet who the ids stand for, so they are left out: their variables can match anything
    def without_ids(self, binding: dict) -> dict:
        constants = {}
        for variable, value in binding.items():
            if not isinstance(value, Id):
                constants[variable] = value
        return constants

    def can_be_identical(self, binding1: dict, binding2: dict, context: ExecutionContext) -> bool:
        return can_be_identical(binding1, binding2, self.dialog, context.model)

    def store_identity(
        self,
        subject_binding: dict,
        item_binding: dict,
        context: ExecutionContext,
    ):
        for variable in subject_binding:
            if variable in item_binding:
                if isinstance(subject_binding[variable], Id) and isinstance(item_binding[variable], Id):
                    identity = Atom("same_as", subject_binding[variable], item_binding[variable])
                    context.solver.solve([Atom("store", [identity])])

    def store_identities(self, bindings: list[dict], context: ExecutionContext):
        for i, binding1 in enumerate(bindings):
            for binding2 in bindings[i + 1 :]:
                self.store_identity(binding1, binding2, context)

    def find_node(self, atoms: list[Atom]) -> None | ExplanationNode:
        atom = atoms[0]
        for node in self.nodes:
            if node.atom == atom:
                return node
        return None

    # finds the expected plan that the subject may be, and the bindings that must be identical
    def find_expected_plan(self, subject: list[Atom], context: ExecutionContext) -> tuple[PlanNode | None, list[dict]]:
        for node in self.nodes:
            if node.is_expected and node.atom is not None:
                bindings = self.find_identities([node.atom], subject, context)
                if bindings is not None:
                    return node, bindings
        return None, []

    # the first plan for a goal with an unknown plan is that plan
    def find_unknown_plan(
        self, subject: list[Atom], rules: list[InductionRule], context: ExecutionContext
    ) -> tuple[PlanNode | None, list[dict]]:

        if subject[0].predicate == "plan":
            matches = self.find_matching_rules(subject, rules, context)
            prediction = self.predict(subject, matches, context)
            if prediction is not None and prediction.rule.plan is None:
                goal = self.find_node(prediction.fact)
                if goal is not None:
                    for node in self.get_children(goal, PlanNode):
                        if node.is_expected and node.atom is None:
                            return node, prediction.bindings
        return None, []

    # which entities must be the same, to make these actions the same? None: they can't be the same
    # it is not known yet who the ids stand for, so they are treated as variables
    def find_identities(self, action1: list[Atom], action2: list[Atom], context: ExecutionContext) -> list[dict] | None:
        ids = {}
        binding = unification(ids_to_variables(action1, ids), ids_to_variables(action2, ids), {})
        if binding is None:
            return None

        # each variable that is bound to another variable, is a pair of ids
        binding1 = {}
        binding2 = {}
        for name, value in binding.items():
            if isinstance(value, Variable):
                binding1[name] = ids[name]
                binding2[name] = ids[value.name]

        if not self.can_be_identical(binding1, binding2, context):
            return None
        return [binding1, binding2]

    def add_node(self, atoms: list[Atom]) -> ExplanationNode:
        node = self.find_node(atoms)
        if node is not None:
            return node

        atom = atoms[0]
        index = len(self.nodes)
        if atom.predicate == "plan":
            new_node = PlanNode(index, atom)
        elif atom.predicate == "goal":
            new_node = GoalNode(index, atom)
        else:
            new_node = EventNode(index, atom)

        self.nodes.append(new_node)
        return new_node

    def link_explanation(self, rule: InductionRule, explanation: ExplanationNode, node: ExplanationNode):
        if is_purpose(rule):
            node.parent = explanation
            # only an event carries out a plan
            if isinstance(node, EventNode) and isinstance(explanation, PlanNode):
                explanation.recognize()
        else:
            node.cause = explanation

    # the children of a goal are the plans for it; the children of a plan are its subgoals and actions
    # in the order of the story
    def get_children(self, parent: ExplanationNode, node_type: type) -> list[ExplanationNode]:
        children = []
        for node in self.nodes:
            if node.parent is parent and isinstance(node, node_type):
                children.append(node)
        return children

    def find_event(self, question: list[Atom], context: ExecutionContext) -> ExplanationNode | None:
        event, binding = find_event(question, self.nodes, self.dialog, self.fact_modules, context.model)

        # the entities in the question are the same as the matching entities in the story
        question_ids = {name: reify_variable(Variable(name)) for name in binding}
        self.store_identity(question_ids, binding, context)
        context.model.get_dialog_context().consolidate_entities(context.model)

        return event

    # the reasons for an event, and for the manner in which it was done, if the question mentions it: "why did he sneak?"
    def explain(self, question: list[Atom], context: ExecutionContext) -> list[Atom]:
        event = self.find_event(question, context)
        if event is None:
            return []

        reasons = []
        for node in [event] + self.find_manners(question, event):
            reason = self.explain_node(node)
            if reason is not None:
                reasons.append(reason)
        return reasons

    # the manner of an event is another fact about the same event; only the ones that are mentioned in the question
    def find_manners(self, question: list[Atom], event: ExplanationNode) -> list[ExplanationNode]:
        predicates = [atom.predicate for atom in make_query(question)]
        manners = []
        for node in self.nodes:
            if isinstance(node, EventNode) and isinstance(event, EventNode) and node is not event:
                if node.atom.arguments[0] == event.atom.arguments[0] and node.atom.predicate in predicates:
                    manners.append(node)
        return manners

    def explain_node(self, event: ExplanationNode) -> Atom | None:
        # that the goal failed is obvious; tell which goal below it failed
        if event.cause is not None and event.cause.outcome == FAILED:
            for goal in self.get_children(event.cause, GoalNode):
                if goal.outcome == FAILED:
                    return Atom("fail", goal.get_content())

        cause = None
        goal_count = 0

        # find the second goal above the event
        # (the first goal in not very informative, unless it has a cause)
        # a goal with a cause has no higher purpose, so the explanation stays with the goals of a single actor
        while event is not None:
            if isinstance(event, GoalNode):
                # that someone wants more of something is obvious; tell why there is not enough of it
                goal_count += 1
                if goal_count == 1 and isinstance(event.cause, ConflictNode):
                    return event.cause.atom
                if goal_count == 2 or event.cause is not None:
                    cause = event.atom
                    break
            event = event.parent

        return cause

    # why was this plan chosen? fail(Plan, Cause): because another plan failed, and what made it fail
    # if there was no other plan, the purpose is the reason
    def explain_choice(self, question: list[Atom], context: ExecutionContext) -> Atom | None:
        event = self.find_event(question, context)
        if event is None:
            return None

        plan = event if isinstance(event, PlanNode) else event.parent
        failed_plan = self.find_replaced_plan(plan)
        if failed_plan is None:
            return self.explain_node(event)

        return Atom("fail", failed_plan.get_content(), failed_plan.outcome_plan.get_content())

    # the latest plan for the same goal that had failed when this one was made
    def find_replaced_plan(self, plan: ExplanationNode | None) -> PlanNode | None:
        if not isinstance(plan, PlanNode) or plan.parent is None:
            return None

        replaced = None
        for other in self.get_children(plan.parent, PlanNode):
            if other is plan:
                break
            if other.outcome == FAILED:
                replaced = other
        return replaced

    def find_consequences(self, question: list[Atom], context: ExecutionContext) -> Atom | None:
        event = self.find_event(question, context)
        if event is None:
            return None

        # an event has consequences as part of a plan
        plan = event if isinstance(event, PlanNode) else event.parent

        for goal in self.get_goals():
            if goal.outcome == FULFILLED and goal.outcome_plan is plan:
                return self.describe_fulfilled_goal(goal)

        for goal in self.get_goals():
            if goal.cause is not None and (goal.cause is event or goal.cause is plan):
                return self.describe_caused_goal(goal)

        return None

    # what would have happened without this event or goal?
    # a goal could have been reached, if a plan for it failed because of something that would not have been there
    def find_prevented_goal(self, question: list[Atom], context: ExecutionContext) -> Atom | None:
        event = self.find_event(question, context)
        if event is None:
            return None

        dependents = self.find_dependents(event)
        for plan in self.nodes:
            if not isinstance(plan, PlanNode) or plan.outcome != FAILED or plan.parent is None or plan in dependents:
                continue
            if plan.outcome_plan in dependents and plan.parent.outcome != FULFILLED:
                return self.find_highest_failure(plan.parent).atom

        return None

    # everything that is only there because of this event or goal, including itself
    def find_dependents(self, event: ExplanationNode) -> list[ExplanationNode]:
        dependents = [event]

        # without the event, its plan would not have been carried out
        if isinstance(event.parent, PlanNode):
            dependents.append(event.parent)

        # the list grows while it is being checked
        i = 0
        while i < len(dependents):
            for node in self.nodes:
                if node not in dependents and dependents[i] in [node.parent, node.cause, node.origin]:
                    dependents.append(node)
            i += 1

        return dependents

    # if a goal failed because this one failed, that is what matters most
    def find_highest_failure(self, goal: ExplanationNode) -> ExplanationNode:
        while goal.parent is not None and goal.parent.outcome == FAILED:
            goal = goal.parent
        return goal

    # enabled(State, Action): the state that was reached, and the plan or goal that it enabled
    # fulfilled(State): the state that was reached
    def describe_fulfilled_goal(self, goal: GoalNode) -> Atom:
        state = goal.get_content()
        enabled = goal.parent

        # it is enabled even if it has not been carried out
        if enabled is None or enabled.atom is None:
            return Atom("fulfilled", state)

        return Atom("enabled", state, enabled.get_content())

    # caused(Goal, Action): what someone wanted because of the event, and what they did about it
    # caused(Goal): what someone wanted because of the event
    def describe_caused_goal(self, goal: GoalNode) -> Atom:
        content = goal.get_content()

        action = self.find_first_action(goal)
        if action is None:
            return Atom("caused", content)

        return Atom("caused", content, [action.atom])

    # the first action that was performed for a goal or plan, or for one of the steps below it
    def find_first_action(self, node: GoalNode | PlanNode) -> ExplanationNode | None:
        actions = self.get_children(node, EventNode)
        if len(actions) > 0:
            return actions[0]

        for child in self.get_children(node, ExplanationNode):
            action = self.find_first_action(child)
            if action is not None:
                return action

        return None

    def get_goals(self) -> list[GoalNode]:
        goals = []
        for node in self.nodes:
            if isinstance(node, GoalNode):
                goals.append(node)
        return goals

    # the steps that tell how it was done; each step is the content of a plan. No steps: not known
    def find_plan(self, question: list[Atom], context: ExecutionContext) -> list[list[Atom]]:
        event = self.find_event(question, context)
        if event is None:
            return []

        plan = event if isinstance(event, PlanNode) else event.parent
        if not isinstance(plan, PlanNode) or plan.is_expected:
            return []

        # a plan is not a way to perform itself
        if event is not plan and self.is_way_to(plan, question[0], context):
            return [plan.get_content()]

        # the plan doesn't tell how it was done; tell what was done to make it possible
        return self.get_preparation(plan)

    # a plan is a way to perform an action if the action can be deduced from it: who walks to a place, goes there
    def is_way_to(self, plan: PlanNode, action: Atom, context: ExecutionContext) -> bool:
        return self.has_effect(plan, [action.flatten()], context)

    # the plans that fulfilled the goals of this plan, in the order of the story
    def get_preparation(self, plan: PlanNode) -> list[list[Atom]]:
        steps = []
        for goal in self.get_children(plan, GoalNode):
            if goal.outcome == FULFILLED:
                steps.append(goal.outcome_plan.get_content())
        return steps
