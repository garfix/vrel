from vrel.core.functions.terms import bind_variables, has_variables
from vrel.core.functions.unification import unification
from vrel.core.functions.variables import generate_variables
from vrel.entity.Atom import Atom
from vrel.entity.BindingResult import BindingResult
from vrel.entity.Id import Id
from vrel.entity.InductionRule import InductionRule
from vrel.entity.Relation import Parameter, Relation
from vrel.interface.SomeModule import SomeModule
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.dsl.load_rules import load_induction_rules
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.StoryTeller import StoryTeller
from vrel.processor.semantic_composer.helper.VariableGenerator import VariableGenerator


class InductionModule(SomeModule):
    """
    This module, inspired by Robert Wilensky's PAM, analyzes the goals and plans of the actors in the story / dialog, and
    tries to predict their next moves
    """

    plan_analyzer: PlanAnalyzer
    fact_induction_rules: list[InductionRule]
    plan_analyzer_rules: list[InductionRule]
    variable_generator: VariableGenerator

    def __init__(
        self,
        facts: SomeModule,
        plan_analyzer_rules: list[InductionRule] = [],
    ) -> None:
        """
        facts: the module that stores the facts of the story
        """
        super().__init__()

        self.add_relation(
            Relation("induce_facts", parameters=[Parameter("body", list[Atom])], query_function=self.induce_facts)
        )
        self.add_relation(
            Relation(
                "analyze_plans",
                parameters=[Parameter("readings", list[Atom]), Parameter("identities", list[Atom])],
                query_function=self.analyze_plans,
            )
        )
        self.add_relation(Relation("log_nodes", parameters=[], query_function=self.log_nodes))
        self.add_relation(
            Relation(
                "explain",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("explanations", list[Atom]),
                ],
                query_function=self.explain,
            )
        )
        self.add_relation(
            Relation(
                "explain_choice",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("explanations", list[Atom]),
                ],
                query_function=self.explain_choice,
            )
        )
        self.add_relation(
            Relation(
                "find_consequences",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("consequence", list[Atom]),
                ],
                query_function=self.find_consequences,
            )
        )
        self.add_relation(
            Relation(
                "find_plan",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("steps", list[list[Atom]]),
                ],
                query_function=self.find_plan,
            )
        )
        self.add_relation(
            Relation(
                "find_prevented_goal",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("goal", list[Atom]),
                ],
                query_function=self.find_prevented_goal,
            )
        )
        self.add_relation(
            Relation(
                "tell_story",
                parameters=[Parameter("request", list[Atom]), Parameter("narrator", Id), Parameter("steps", list[Atom])],
                query_function=self.tell_story,
            )
        )
        # the concepts of plan analysis: what the analyzer has found
        # anything else in a story is an event or a state, and belongs to the application
        self.add_relation(
            Relation("plan", parameters=[Parameter("action", list[Atom])], query_function=self.query_concept)
        )
        self.add_relation(
            Relation(
                "goal",
                parameters=[Parameter("person", "person"), Parameter("state", list[Atom])],
                query_function=self.query_concept,
            )
        )
        self.add_relation(
            Relation(
                "conflict",
                parameters=[
                    Parameter("goal1", list[Atom]),
                    Parameter("goal2", list[Atom]),
                    Parameter("resource", str),
                    Parameter("owner", "thing"),
                ],
                query_function=self.query_concept,
            )
        )
        self.rules = {}
        self.variable_generator = VariableGenerator("ID")

        # the analyzer contains data that need to persist between sentences
        self.plan_analyzer = PlanAnalyzer([facts, self])
        self.fact_induction_rules = []
        self.plan_analyzer_rules = [*plan_analyzer_rules]

    def import_fact_induction_rules(self, path: str):
        self.fact_induction_rules.extend(load_induction_rules(path))

    def import_plan_analyzer_rules(self, path: str):
        self.plan_analyzer_rules.extend(load_induction_rules(path))

    # ('goal', person, [state]), ('plan', [action]), ('conflict', [goal1], [goal2], resource, owner)
    def query_concept(self, arguments: list, context: ExecutionContext) -> BindingResult:
        pattern = Atom(context.relation.predicate, *arguments)
        bindings = []
        for node in self.plan_analyzer.nodes:
            # an expected plan has not happened
            if not node.is_expected:
                binding = unification(node.atom, pattern, {}, self.same_as_handler)
                if binding is not None:
                    bindings.append(binding)
        return BindingResult(bindings)

    # ('induce_facts', [body-atoms])
    def induce_facts(self, arguments: list, context: ExecutionContext) -> list[list]:
        atoms = arguments[0]

        if has_variables(atoms):
            raise Exception(f"Cannot induce facts based on unbound atoms. Please reify {atoms}")

        for rule in self.fact_induction_rules:
            variable_map = {}
            antecedent = generate_variables(rule.antecedent, self.variable_generator, variable_map)
            consequent = [generate_variables(atom, self.variable_generator, variable_map) for atom in rule.consequent]
            binding = unification(antecedent, atoms, {}, self.same_as_handler)
            if binding is not None:
                bound_consequent = bind_variables(consequent, binding)
                context.solver.solve([Atom("store", bound_consequent)])
        return [[None]]

    # ('analyze_plans', [readings], result-variable)
    # chooses a reading of the sentence, and returns its identities
    def analyze_plans(self, arguments: list, context: ExecutionContext) -> list[list]:
        readings = arguments[0]

        if has_variables(readings):
            raise Exception(f"Cannot analyze plans based on unbound atoms. Please reify {readings}")

        reading = self.plan_analyzer.analyze(readings, self.plan_analyzer_rules, context)

        return [[None, reading.arguments[1]]]

    # ('log_nodes')
    def log_nodes(self, arguments: list, context: ExecutionContext) -> list[list]:
        context.logger.add_section("Causal nodes", "")

        for i, a in enumerate(self.plan_analyzer.nodes):
            context.logger.add_value(i, a)

        return [[]]

    def explain(self, arguments: list, context: ExecutionContext) -> list[list]:
        question, _ = arguments

        explanations = self.plan_analyzer.explain(question, context)

        if len(explanations) == 0:
            return []

        return [[None, explanations]]

    def explain_choice(self, arguments: list, context: ExecutionContext) -> list[list]:
        question, _ = arguments

        explanation = self.plan_analyzer.explain_choice(question, context)

        if not explanation:
            return []

        return [[None, [explanation]]]

    def find_consequences(self, arguments: list, context: ExecutionContext) -> list[list]:
        question, _ = arguments

        consequence = self.plan_analyzer.find_consequences(question, context)

        if not consequence:
            return []

        return [[None, [consequence]]]

    def find_prevented_goal(self, arguments: list, context: ExecutionContext) -> list[list]:
        question, _ = arguments

        goal = self.plan_analyzer.find_prevented_goal(question, context)

        if not goal:
            return []

        return [[None, [goal]]]

    # ('tell_story', [narrate(Person)], narrator, steps)
    def tell_story(self, arguments: list, context: ExecutionContext) -> list[list]:
        narrator = arguments[0][0].arguments[0]
        if not isinstance(narrator, Id):
            return []
        steps = StoryTeller(self.plan_analyzer, narrator, context).tell()
        if len(steps) == 0:
            return []
        return [[None, narrator, steps]]

    def find_plan(self, arguments: list, context: ExecutionContext) -> list[list]:
        question, _ = arguments

        steps = self.plan_analyzer.find_plan(question, context)

        if len(steps) == 0:
            return []

        return [[None, steps]]
