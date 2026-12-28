from vrel.core.functions.id_unification import id_unification
from vrel.core.functions.helper import hash_it
from vrel.core.functions.terms import bind_variables
from vrel.core.functions.variables import generate_constants, reify_variable, variablize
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
from vrel.module.induction.Link import Link
from vrel.module.induction.PlanNode import PlanNode, is_unknown_plan
from vrel.module.induction.clause_check import can_be_identical
from vrel.module.induction.find_event import find_event
from vrel.module.induction.match import match
from vrel.module.transform.query import make_query
from vrel.processor.semantic_composer.helper.VariableGenerator import VariableGenerator


# Based on MicroPAM (see https://github.com/garfix/micropam)
class PlanAnalyzer:

    induction_model: SomeModel
    event_memory: PlainReadWriteModule
    nodes = list[ExplanationNode]
    known_links = list
    try_check: dict
    generator: int
    variable_generator: VariableGenerator
    dialog: list[Atom]

    def __init__(self, induction_model: SomeModel, event_memory: PlainReadWriteModule):
        self.induction_model = induction_model
        self.event_memory = event_memory
        self.known_facts = []
        self.try_check = {}
        self.nodes: list[ExplanationNode] = []
        self.generator = 0
        self.variable_generator = VariableGenerator("PA")
        self.dialog = []

    def justify(
        self,
        sentence: list[Atom],
        induction_rules: list[InductionRule],
        context: ExecutionContext,
    ):
        chain: list[Link] = []
        current_subject = sentence
        node_count = len(self.nodes)

        while True:

            # if current_subject is a known fact, an explanation is found
            if self.predicted(current_subject, induction_rules, context):
                break

            # if current_subject carries out an expected plan, an explanation is found as well
            if self.is_expected_plan(current_subject):
                break

            # an expected plan is a sufficient explanation, but only if its goal can't be explained any further
            if self.check_init_req(chain) and not self.has_explanation(current_subject, induction_rules):
                break

            chain.append(Link(current_subject, induction_rules[:]))

            current_subject = self.try_inference(chain, context)
            if not current_subject:
                break

        if current_subject:
            self.chain_to_nodes(current_subject, chain, context)
            self.store_outcomes(sentence)
        else:
            # a failed explanation leaves no traces
            self.nodes = self.nodes[:node_count]
            self.update_db(sentence, context)

    def chain_to_nodes(self, current_subject: list[Atom], chain: list[Link], context: ExecutionContext):
        for link in reversed(chain):
            self.update_db(link.atoms, context)
        self.update_db(current_subject, context)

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

    # looks for a goal episode whose source is a theme, or an unknown plan
    def check_init_req(self, chain: list[Link]):

        if len(chain) > 2:
            # source is an unknown plan
            a = chain[len(chain) - 1].atoms[0]
            # empty check
            if a.predicate == "plan" and a.arguments[0] == "variable":
                return True

    # an expected plan is already part of an explanation: it has a goal
    def is_expected_plan(self, current_subject: list[Atom]):
        node = self.find_node(current_subject)
        return isinstance(node, PlanNode) and node.parent is not None

    def match_antecedent(self, rule: InductionRule, subject: list[Atom]) -> dict | None:
        # a rule for an event doesn't apply to a goal or plan, even if the event can be deduced from it
        if subject[0].predicate in ["goal", "plan"] and rule.antecedent[0].predicate not in ["goal", "plan"]:
            return None

        return match(rule.antecedent, subject, {}, self.induction_model, self.event_memory)

    # is there a rule that explains this subject?
    def has_explanation(self, current_subject: list[Atom], induction_rules: list[InductionRule]):
        query = make_query(current_subject)
        for rule in induction_rules:
            if self.match_antecedent(rule, query) is not None:
                return True
        return False

    def predicted(
        self,
        current_subject: list,
        induction_rules: list[InductionRule],
        context: ExecutionContext,
    ):
        # if Q is known, and there is a rule that induces P => Q, and the current subject is P,
        # then P was predicted and may be added as a known fact

        current_subject_query = make_query(current_subject)

        # consider all known facts (item_list) and all rules (induction_rules)
        for rule in induction_rules:

            # match the antecedent to the current subject
            subject_binding = self.match_antecedent(rule, current_subject_query)
            if subject_binding is not None:

                # bind constants, but not id's, because their identity has not yet been established, so they will seem different,
                # even though they may be identical
                sb = dict(filter(lambda kv: not isinstance(kv[1], Id), subject_binding.items()))

                for item in self.known_facts:

                    # match the consequent to the known item
                    item_binding = match(rule.consequent, make_query(item), sb, self.induction_model, self.event_memory)

                    if item_binding is not None and self.can_be_identical(subject_binding, item_binding, context):

                        ib = dict(filter(lambda kv: not isinstance(kv[1], Id), item_binding.items()))

                        # the equality between dialog variables that connect two sentences can now be stored
                        # self.store_identity(subject_binding, item_binding, context)

                        if rule.plan is not None:
                            if self.predicted_plan(
                                rule.plan, current_subject, subject_binding, item_binding, item, context
                            ):
                                return True
                        else:
                            if self.predicted_no_plan(
                                rule, current_subject, subject_binding, item_binding, item, context
                            ):
                                return True

        return False

    def predicted_no_plan(self, rule: InductionRule, bottom, subject_binding, item_binding, top: list[Atom], context):
        self.link_explanation(rule, self.add_node(top, context), self.add_node(bottom, context))
        self.store_identity(subject_binding, item_binding, context)
        return True

    def predicted_plan(self, rule_plan, bottom, subject_binding, item_binding, top: list[Atom], context):
        top_node = self.find_node(top)
        bottom_node = self.find_node(bottom)
        plan_node_index = top_node.get_first_attempt()

        if plan_node_index is None:
            return False

        plan_node = self.nodes[plan_node_index]

        plan_binding = self.plan_match(plan_node, rule_plan, subject_binding)
        if plan_binding is None:
            return False

        if not self.can_be_identical(subject_binding, plan_binding, context):
            return False

        # now it is known which plan it is
        if plan_node.is_unknown() and not is_unknown_plan(rule_plan[0]):
            plan = bind_variables(rule_plan[0], item_binding | subject_binding)
            plan_node.set_potential_plan(generate_constants(plan, self.variable_generator, {}))

        self.link_nodes(plan_node, bottom_node)

        self.store_identity(subject_binding, plan_binding, context)
        self.store_identity(plan_binding, item_binding, context)
        self.store_identity(subject_binding, item_binding, context)

        return True

    def plan_match(self, plan_node: PlanNode, rule_plan: list[Atom], subject_binding: dict) -> dict | None:

        # an unknown plan can be any plan
        if plan_node.is_unknown() or is_unknown_plan(rule_plan[0]):
            return {}

        if not plan_node.is_empty():
            plan = plan_node.get_atom()
        elif len(plan_node.get_potential_plans()) > 0:
            plan = plan_node.get_potential_plans()[0]
        else:
            return None

        # leave out the ids, because their identity has not yet been established
        sb = dict(filter(lambda kv: not isinstance(kv[1], Id), subject_binding.items()))
        return match(rule_plan, [plan], sb, self.induction_model, self.event_memory)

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

    def try_inference(self, chain: list[Link], context: ExecutionContext):
        # chain is a list of [cd, all_inference_rules]
        # return the lhs of the first match, and extend the chain
        current_subject = None
        while len(chain) > 0:
            last_link = chain.pop()
            # try all inference rules in the cd
            # if the cd matches a rule, add it to the chain
            # and return the bound lhs of the rule
            current_subject = self.try_rules(last_link.atoms, last_link.rules[:], chain, context)
            if current_subject is not None:
                break

        if current_subject:
            return current_subject

        return None

    def try_rules(self, current_subject, rules: list[InductionRule], chain: list[Link], context: ExecutionContext):
        # match cd with the rhs of each of the rules
        # if a match occurs, return a binding with the lhs of the rule
        last_rule = None
        binding = None
        while len(rules) > 0:
            last_rule = rules.pop()
            cs = make_query(current_subject)
            binding = self.match_antecedent(last_rule, cs)

            # if the combination of antecedent and binding has happened before, skip it
            hash = hash_it([last_rule.antecedent, binding])
            if hash in self.try_check:
                continue
            else:
                self.try_check[hash] = True

            if binding is not None:
                break

        if binding is not None:
            chain.append(Link(current_subject, rules))

            variable_map = {}

            c1 = bind_variables(last_rule.consequent, binding)
            c2 = generate_constants(c1, self.variable_generator, variable_map)

            node1 = self.add_node(current_subject, context)
            node2 = self.add_node(c2, context)
            plan_node = None

            if last_rule.plan:
                self.generator += 1
                atoms = [Atom("plan", "variable", self.generator)]
                plan_node = self.add_node(atoms, context)
                potential_plan = generate_constants(
                    bind_variables(last_rule.plan[0], binding),
                    self.variable_generator,
                    variable_map,
                )
                plan_node.add_potential_plan(potential_plan)
                chain.append(Link(atoms, rules))

                self.link_nodes(node2, plan_node)
                if last_rule.create_link:
                    self.link_nodes(plan_node, node1)

            else:
                self.link_explanation(last_rule, node2, node1)

            return c2

        return None

    def update_db(self, sentence: list[Atom], context: ExecutionContext):

        self.known_facts.append(sentence)

    def find_node(self, atoms: list[Atom]) -> None | ExplanationNode:
        atom = atoms[0]
        for index, node in enumerate(self.nodes):
            if node.get_atom() == atom:
                return node
        return None

    def find_potential_node(self, atoms: list[Atom], context):
        for node in self.nodes:
            if isinstance(node, PlanNode):
                for potential_plan in node.get_potential_plans():
                    id_bindings = id_unification([potential_plan], atoms, [])
                    if id_bindings is not None:
                        b1, b2 = self.process_id_unification_result(id_bindings)
                        if self.can_be_identical(b1, b2, context):
                            self.store_identity(b1, b2, context)
                            return node
        return None

    def process_id_unification_result(self, result: list[list[Atom, Atom]]):
        b1 = {}
        b2 = {}

        for duo in result:
            variable = self.variable_generator.next()
            b1[variable] = duo[0]
            b2[variable] = duo[1]

        return b1, b2

    def add_node(self, atoms: list[Atom], context) -> ExplanationNode:
        node = self.find_node(atoms)
        if node is not None:
            return node

        node = self.find_potential_node(atoms, context)
        if node is not None:
            node.set_atom(atoms[0])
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
            self.link_nodes(explanation, node)
        else:
            node.cause = explanation

    def link_nodes(self, parent: ExplanationNode, child: ExplanationNode):
        if isinstance(parent, GoalNode):
            if isinstance(child, PlanNode):
                parent.add_attempt(child.id)
        elif isinstance(parent, PlanNode):
            if isinstance(child, GoalNode):
                parent.add_subepisode(child.id)
            elif isinstance(child, ActionNode):
                parent.add_action(child.id)

        child.parent = parent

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

        if enabled is None or (isinstance(enabled, PlanNode) and enabled.is_empty()):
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
        if isinstance(node, PlanNode) and len(node.get_actions()) > 0:
            return self.nodes[node.get_actions()[0]]

        for child_id in node.get_subepisodes():
            action = self.find_first_action(self.nodes[child_id])
            if action is not None:
                return action

        return None

    def get_goals(self) -> list[GoalNode]:
        goals = []
        for node in self.nodes:
            if isinstance(node, GoalNode):
                goals.append(node)
        return goals

    def find_plan(self, question: list[Atom], context: ExecutionContext) -> Atom | None:
        event = self.find_event(question, context)
        if event is None:
            return None

        plan = event if isinstance(event, PlanNode) else event.parent
        if not isinstance(plan, PlanNode) or plan.is_empty():
            return None

        # a plan is not a way to perform itself
        if event is not plan and self.is_way_to(plan, question[0]):
            return plan.get_atom()

        # the plan doesn't tell how it was done; tell what was done to make it possible
        return self.get_preparation(plan)

    # a plan is a way to perform an action if the action can be deduced from it: who walks to a place, goes there
    def is_way_to(self, plan: PlanNode, action: Atom) -> bool:
        return self.has_effect(plan, [Atom(action.predicate, *action.arguments)])

    # the plans that fulfilled the goals of this plan, in the order of the story: plan1, or and(plan1, and(plan2, plan3))
    def get_preparation(self, plan: PlanNode) -> Atom | None:
        preparation = None
        for goal_id in reversed(plan.get_subepisodes()):
            goal = self.nodes[goal_id]
            if goal.outcome == FULFILLED:
                step = goal.outcome_plan.get_atom()
                if preparation is None:
                    preparation = step
                else:
                    preparation = Atom("and", [step], [preparation])
        return preparation
