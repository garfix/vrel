from vrel.core.functions.id_unification import id_unification
from vrel.core.functions.terms import bind_variables
from vrel.core.functions.variables import generate_constants, reify_variable
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.InductionRule import InductionRule
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Variable import Variable
from vrel.interface.SomeModel import SomeModel
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.induction.ActionNode import ActionNode
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.GoalNode import FULFILLED, GoalNode
from vrel.module.induction.Inference import Inference
from vrel.module.induction.PlanNode import PlanNode
from vrel.module.induction.Prediction import Prediction
from vrel.module.induction.clause_check import can_be_identical
from vrel.module.induction.find_event import find_event
from vrel.module.induction.match import match
from vrel.module.transform.query import make_query
from vrel.processor.semantic_composer.helper.VariableGenerator import VariableGenerator


# in a rule, `plan()` means: there is a plan, but it's not known which one
def is_unknown_plan(plan: list[Atom]) -> bool:
    return plan[0].predicate == "plan" and len(plan[0].arguments) == 0


# Based on MicroPAM (see https://github.com/garfix/micropam)
class PlanAnalyzer:

    induction_model: SomeModel
    event_memory: PlainReadWriteModule
    nodes: list[ExplanationNode]
    known_facts: list[list[Atom]]
    variable_generator: VariableGenerator
    dialog: list[Atom]

    def __init__(self, induction_model: SomeModel, event_memory: PlainReadWriteModule):
        self.induction_model = induction_model
        self.event_memory = event_memory
        self.known_facts = []
        self.nodes = []
        self.variable_generator = VariableGenerator("PA")
        self.dialog = []

    def justify(self, sentence: list[Atom], rules: list[InductionRule], context: ExecutionContext):
        steps = self.find_explanation(sentence, [], rules, context)
        self.known_facts.append(sentence)

        if steps is not None:
            for step in steps:
                if isinstance(step, Inference):
                    self.record_inference(step, context)
                else:
                    self.record_prediction(step, context)
            self.store_outcomes(sentence)

    # extends the steps, that lead from the event to the subject, to a complete explanation; None: there isn't any
    # this is just a search: the results are recorded when the explanation is complete
    def find_explanation(
        self,
        subject: list[Atom],
        steps: list[Inference],
        rules: list[InductionRule],
        context: ExecutionContext,
    ) -> list[Inference | Prediction] | None:

        prediction = self.predict(subject, rules, context)
        if prediction is not None:
            return steps + [prediction]

        # use each rule only once, to avoid endless explanations
        used_rules = [step.rule for step in steps]
        has_rule = False

        # specific rules are placed below general ones, so start with the last one
        for rule in reversed(rules):
            inference = self.infer(subject, rule, context)
            if inference is None:
                continue
            has_rule = True

            if rule in used_rules:
                continue

            # an expected plan is already part of an explanation
            if inference.expected_plan is not None:
                return steps + [inference]

            explanation = self.find_explanation(inference.explanation, steps + [inference], rules, context)
            if explanation is not None:
                return explanation

        # the goal of a plan that is now expected is a sufficient explanation, if it can't be explained any further
        if not has_rule and len(steps) > 0 and steps[-1].rule.plan is not None:
            return steps

        return None

    # X => B, or X => plan => B, for a known B: X was predicted
    def predict(self, subject: list[Atom], rules: list[InductionRule], context: ExecutionContext) -> Prediction | None:
        for rule in rules:
            subject_binding = self.match_antecedent(rule, make_query(subject))
            if subject_binding is None:
                continue

            for fact in self.known_facts:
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

        constants = self.without_ids(subject_binding)
        fact_binding = match(rule.consequent, make_query(fact), constants, self.induction_model, self.event_memory)
        if fact_binding is None or not self.can_be_identical(subject_binding, fact_binding, context):
            return None

        if rule.plan is None:
            return Prediction(subject, rule, fact, None, [subject_binding, fact_binding])

        # the subject must fit the plan that is expected for the goal
        goal = self.find_node(fact)
        if goal is None:
            return None

        plans = self.get_children(goal, PlanNode)
        if len(plans) == 0:
            return None

        plan_binding = self.plan_match(plans[0], rule.plan, subject_binding)
        if plan_binding is None or not self.can_be_identical(subject_binding, plan_binding, context):
            return None

        return Prediction(subject, rule, fact, plans[0], [subject_binding, plan_binding, fact_binding])

    # X => B, or X => plan => B, for a new B
    def infer(self, subject: list[Atom], rule: InductionRule, context: ExecutionContext) -> Inference | None:
        binding = self.match_antecedent(rule, make_query(subject))
        if binding is None:
            return None

        variable_map = {}
        explanation = generate_constants(
            bind_variables(rule.consequent, binding), self.variable_generator, variable_map
        )

        plan = None
        if rule.plan is not None and not is_unknown_plan(rule.plan):
            plan = generate_constants(bind_variables(rule.plan[0], binding), self.variable_generator, variable_map)

        expected_plan, bindings = self.find_expected_plan(explanation, context)

        return Inference(subject, rule, explanation, plan, expected_plan, bindings)

    def record_inference(self, step: Inference, context: ExecutionContext):
        self.known_facts.append(step.explanation)

        if step.expected_plan is not None:
            step.expected_plan.recognize(step.explanation[0])

        node = self.add_node(step.subject)
        explanation = self.add_node(step.explanation)

        if step.rule.plan is None:
            self.link_explanation(step.rule, explanation, node)
        else:
            plan_node = PlanNode(len(self.nodes), step.plan, is_expected=True)
            plan_node.parent = explanation
            self.nodes.append(plan_node)
            if step.rule.create_link:
                node.parent = plan_node

        self.store_identities(step.bindings, context)

    def record_prediction(self, step: Prediction, context: ExecutionContext):
        explanation = self.add_node(step.fact)
        node = self.add_node(step.subject)

        if step.rule.plan is None:
            self.link_explanation(step.rule, explanation, node)
        else:
            # now it is known which plan it is
            if step.plan_node.plan is None and not is_unknown_plan(step.rule.plan):
                subject_binding, _, fact_binding = step.bindings
                plan = bind_variables(step.rule.plan[0], fact_binding | subject_binding)
                step.plan_node.plan = generate_constants(plan, self.variable_generator, {})
            node.parent = step.plan_node

        self.store_identities(step.bindings, context)

    # the event carries out a plan: which goals, of any actor, are fulfilled by the effects of this plan?
    def store_outcomes(self, sentence: list[Atom]):
        event = self.find_node(sentence)
        if event is None or not isinstance(event.parent, PlanNode):
            return

        plan = event.parent
        for goal in self.get_goals():
            if goal.outcome is None and self.has_effect(plan, goal.get_atom().arguments[0]):
                goal.set_outcome(FULFILLED, plan)

    # can the state be deduced from the plan?
    def has_effect(self, plan: PlanNode, state: list[Atom]) -> bool:
        for atom in state:
            # that something is not known to be the case, does not mean that the plan prevented it
            if atom.predicate == "not":
                return False
            if len(self.induction_model.find_relations(atom.predicate)) == 0:
                return False

        effect = match(state, make_query([plan.get_atom()]), {}, self.induction_model, self.event_memory)
        return effect is not None

    def match_antecedent(self, rule: InductionRule, subject: list[Atom]) -> dict | None:
        # a rule for an event doesn't apply to a goal or plan, even if the event can be deduced from it
        if subject[0].predicate in ["goal", "plan"] and rule.antecedent[0].predicate not in ["goal", "plan"]:
            return None

        return match(rule.antecedent, subject, {}, self.induction_model, self.event_memory)

    def plan_match(self, plan_node: PlanNode, rule_plan: list[Atom], subject_binding: dict) -> dict | None:

        # an unknown plan can be any plan
        if plan_node.plan is None or is_unknown_plan(rule_plan):
            return {}

        constants = self.without_ids(subject_binding)
        return match(rule_plan, [plan_node.plan], constants, self.induction_model, self.event_memory)

    # different ids may turn out to be the same entity, so they can't be used to match
    def without_ids(self, binding: dict) -> dict:
        constants = {}
        for variable, value in binding.items():
            if not isinstance(value, Id):
                constants[variable] = value
        return constants

    def can_be_identical(self, binding1: dict, binding2: dict, context: ExecutionContext) -> bool:
        return can_be_identical(binding1, binding2, self.dialog, context.model.get_same_as_handler())

    def store_identity(
        self,
        subject_binding: dict,
        item_binding: dict,
        context: ExecutionContext,
    ):
        for variable in subject_binding:
            if variable in item_binding:
                if isinstance(subject_binding[variable], Id) and isinstance(item_binding[variable], Id):
                    context.solver.write_atom(Atom("same_as", subject_binding[variable], item_binding[variable]))

    def store_identities(self, bindings: list[dict], context: ExecutionContext):
        for i, binding1 in enumerate(bindings):
            for binding2 in bindings[i + 1 :]:
                self.store_identity(binding1, binding2, context)

    def find_node(self, atoms: list[Atom]) -> None | ExplanationNode:
        atom = atoms[0]
        for node in self.nodes:
            if not node.is_expected and node.get_atom() == atom:
                return node
        return None

    # finds the expected plan that the subject may be, and the bindings that must be identical
    def find_expected_plan(self, subject: list[Atom], context: ExecutionContext) -> tuple[PlanNode | None, list[dict]]:
        for node in self.nodes:
            if node.is_expected and node.plan is not None:
                id_bindings = id_unification([node.plan], subject, [])
                if id_bindings is not None:
                    b1, b2 = self.process_id_unification_result(id_bindings)
                    if self.can_be_identical(b1, b2, context):
                        return node, [b1, b2]
        return None, []

    def process_id_unification_result(self, result: list[list[Atom, Atom]]):
        b1 = {}
        b2 = {}

        for duo in result:
            variable = self.variable_generator.next()
            b1[variable] = duo[0]
            b2[variable] = duo[1]

        return b1, b2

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
            new_node = ActionNode(index, atom)

        self.nodes.append(new_node)
        return new_node

    def link_explanation(self, rule: InductionRule, explanation: ExplanationNode, node: ExplanationNode):
        # a goal or plan explains the purpose of the node; an event or state explains its cause
        if rule.consequent[0].predicate in ["goal", "plan"]:
            node.parent = explanation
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
        event, binding = find_event(question, self.nodes, self.induction_model, self.event_memory, self.dialog)

        # the entities in the question are the same as the matching entities in the story
        question_ids = {name: reify_variable(Variable(name)) for name in binding}
        self.store_identity(question_ids, binding, context)
        context.model.get_dialog_context().consolidate_entities(context.model)

        return event

    def explain(self, question: list[Atom], context: ExecutionContext):
        event = self.find_event(question, context)

        cause = None
        goal_count = 0

        # find the second goal above the event
        # (the first goal in not very informative, unless it has a cause)
        # a goal with a cause has no higher purpose, so the explanation stays with the goals of a single actor
        while event is not None:
            if isinstance(event, GoalNode):
                goal_count += 1
                if goal_count == 2 or event.cause is not None:
                    cause = event.get_atom()
                    break
            event = event.parent

        return cause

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

    # enabled(State, Action): the state that was reached, and the plan or goal that it enabled
    # fulfilled(State): the state that was reached
    def describe_fulfilled_goal(self, goal: GoalNode) -> Atom:
        state = goal.get_atom().arguments[0]
        enabled = goal.parent

        if enabled is None or enabled.is_expected:
            return Atom("fulfilled", state)

        return Atom("enabled", state, enabled.get_atom().arguments[0])

    # caused(Goal, Action): what someone wanted because of the event, and what they did about it
    # caused(Goal): what someone wanted because of the event
    def describe_caused_goal(self, goal: GoalNode) -> Atom:
        content = goal.get_atom().arguments[0]

        action = self.find_first_action(goal)
        if action is None:
            return Atom("caused", content)

        return Atom("caused", content, [action.get_atom()])

    # the first action that was performed for a goal or plan, or for one of the steps below it
    def find_first_action(self, node: GoalNode | PlanNode) -> ExplanationNode | None:
        actions = self.get_children(node, ActionNode)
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
        if event is not plan and self.is_way_to(plan, question[0]):
            return [plan.get_atom().arguments[0]]

        # the plan doesn't tell how it was done; tell what was done to make it possible
        return self.get_preparation(plan)

    # a plan is a way to perform an action if the action can be deduced from it: who walks to a place, goes there
    def is_way_to(self, plan: PlanNode, action: Atom) -> bool:
        return self.has_effect(plan, [Atom(action.predicate, *action.arguments)])

    # the plans that fulfilled the goals of this plan, in the order of the story
    def get_preparation(self, plan: PlanNode) -> list[list[Atom]]:
        steps = []
        for goal in self.get_children(plan, GoalNode):
            if goal.outcome == FULFILLED:
                steps.append(goal.outcome_plan.get_atom().arguments[0])
        return steps
