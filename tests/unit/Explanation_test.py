import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.module.DeductionModule import DeductionModule
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.PlanNode import PlanNode

JOHN = Id("John", "person")


class EventModule(PlainReadWriteModule):
    def __init__(self) -> None:
        super().__init__()
        for predicate in ["shout", "wave", "promise", "argue", "plan"]:
            self.add_event(predicate, 1)
        self.add_event("goal", 2)

    def add_event(self, predicate: str, argument_count: int):
        parameters = [Parameter(f"argument{i}", None) for i in range(argument_count)]
        self.add_relation(Relation(predicate, parameters=parameters, query_function=self.common_query))

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.query(context.relation, arguments)


class ModelContext:
    """
    The part of the execution context that the analyzer uses
    """

    def __init__(self, model: Model) -> None:
        self.model = model
        self.solver = Solver(model)


class TestExplanation(unittest.TestCase):
    """
    Tests the algorithm in docs/techniques/plan-analysis.md
    """

    def explain(self, rules: str, events: list[str | Atom], deductions: str = "") -> PlanAnalyzer:
        event_memory = EventModule()
        deduction_rules = SimpleInferenceRuleParser().parse_rules(deductions)
        model = Model([event_memory, DeductionModule(deduction_rules), SameAsModule()])
        analyzer = PlanAnalyzer(model, event_memory)
        for event in events:
            atom = event if isinstance(event, Atom) else Atom(event, JOHN)
            reading = Atom("reading", [atom], [])
            analyzer.analyze(
                [reading], SimpleInferenceRuleParser().parse_induction_rules(rules), ModelContext(model)
            )
        return analyzer

    def get_path(self, analyzer: PlanAnalyzer, event: str) -> list[str]:
        """
        Returns the predicates of the plans and goals above the event
        """
        path = []
        node = analyzer.find_node([Atom(event, JOHN)])
        while node is not None and node.parent is not None:
            node = node.parent
            path.append(node.get_content()[0].predicate)
        return path

    def test_try_next_rule(self):
        """
        The last rule is tried first. It leads nowhere, so the rule above it is used, and nothing remains of the attempt
        """
        analyzer = self.explain(
            """
            goal(E1, get_attention(E1)) => wave(E1).
            plan(call(E1)) => goal(E1, get_attention(E1)).
            shout(E1) => plan(call(E1)).
            shout(E1) => plan(sing(E1)).
            plan(sing(E1)) => goal(E1, entertain(E1)).
            """,
            ["wave", "shout"],
        )
        self.assertEqual(self.get_path(analyzer, "shout"), ["call", "get_attention"])
        # wave, shout, call, get attention
        self.assertEqual(len(analyzer.nodes), 4)

    def test_rule_is_about_event_itself(self):
        """
        Who promises to shout, has not shouted yet
        """
        rules = """
            goal(E1, get_attention(E1)) => wave(E1).
            plan(call(E1)) => goal(E1, get_attention(E1)).
            shout(E1) => plan(call(E1)).
            """
        promise = Atom("promise", JOHN).mod(Atom("shout", JOHN))

        # nothing is explained, so there are no nodes
        self.assertEqual(self.explain(rules, ["wave", promise]).nodes, [])

        # other atoms of the rule may be about the embedded clause
        rules += "promise(E1), shout(E1) => plan(call(E1))."
        self.assertGreater(len(self.explain(rules, ["wave", promise]).nodes), 0)

    # John shouts to be heard, and he wants to be heard for a debate
    DEBATE = """
        goal(E1, win(E1)) => wave(E1).
        plan(debate(E1)) => goal(E1, win(E1)).
        goal(E1, be_heard(E1)) => plan(debate(E1)).
        plan(call(E1)) => goal(E1, be_heard(E1)).
        shout(E1) => plan(call(E1)).
        argue(E1) => plan(debate(E1)).

        goal(E1, make_peace(E1)) => quarrel(E1).
        promise(E1) => goal(E1, make_peace(E1)).
    """

    def find_plan(self, analyzer: PlanAnalyzer, predicate: str) -> PlanNode:
        plans = []
        for node in analyzer.nodes:
            if isinstance(node, PlanNode) and node.get_content()[0].predicate == predicate:
                plans.append(node)
        self.assertEqual(len(plans), 1)
        return plans[0]

    def test_inferred_plan_is_expected(self):
        """
        Only an event carries out a plan; the plans further up are just expected
        """
        analyzer = self.explain(self.DEBATE, ["wave", "shout"])
        self.assertFalse(self.find_plan(analyzer, "call").is_expected)
        self.assertTrue(self.find_plan(analyzer, "debate").is_expected)

        # it remains the same plan
        analyzer = self.explain(self.DEBATE, ["wave", "shout", "argue"])
        self.assertFalse(self.find_plan(analyzer, "debate").is_expected)

    def test_expected_plan_is_no_cause(self):
        """
        There is no reaction to a debate that has not been held
        """
        deductions = "quarrel(E1) :- plan(debate(E1))."

        analyzer = self.explain(self.DEBATE, ["wave", "shout", "promise"], deductions)
        self.assertEqual(self.get_path(analyzer, "promise"), [])

        analyzer = self.explain(self.DEBATE, ["wave", "shout", "argue", "promise"], deductions)
        self.assertEqual(self.get_path(analyzer, "promise"), ["make_peace"])

    def test_no_explanation(self):
        analyzer = self.explain(
            """
            shout(E1) => plan(sing(E1)).
            plan(sing(E1)) => goal(E1, entertain(E1)).
            """,
            ["shout"],
        )
        # only the event itself is known
        self.assertEqual(analyzer.nodes, [])
        self.assertEqual(analyzer.known_facts, [[Atom("shout", JOHN)]])

    def test_circular_rules(self):
        """
        C2 is new in each step, so the goals are never the same
        """
        analyzer = self.explain(
            """
            shout(E1) => goal(E1, have(C1, E1)).
            goal(E1, have(C1, E1)) => goal(E1, get(C2, E1)).
            goal(E1, get(C1, E1)) => goal(E1, have(C2, E1)).
            """,
            ["shout"],
        )
        self.assertEqual(analyzer.nodes, [])

    def test_theme(self):
        """
        A theme is a goal that needs no explanation
        """
        rules = "shout(E1) => plan(call(E1)) => goal(E1, get_attention(E1))."
        theme = "theme(get_attention(E1))."

        # the explanation leads to a goal, but not to something that is known
        analyzer = self.explain(rules, ["shout"])
        self.assertEqual(analyzer.nodes, [])

        analyzer = self.explain(rules, ["shout"], theme)
        self.assertEqual(self.get_path(analyzer, "shout"), ["call", "get_attention"])

        # an extra rule that leads nowhere makes no difference
        analyzer = self.explain(rules + "goal(E1, get_attention(E1)) => goal(E1, be_famous(E1)).", ["shout"], theme)
        self.assertEqual(self.get_path(analyzer, "shout"), ["call", "get_attention"])

        # a theme can be explained, if there is a reason for it in the story
        analyzer = self.explain(rules + "goal(E1, get_attention(E1)) => wave(E1).", ["wave", "shout"], theme)
        goal = analyzer.get_goals()[0]
        self.assertEqual(goal.cause.atom, Atom("wave", JOHN))
