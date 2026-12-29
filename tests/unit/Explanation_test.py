import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer

JOHN = Id("John", "person")


class EventModule(PlainReadWriteModule):
    def __init__(self) -> None:
        super().__init__()
        for predicate in ["shout", "wave", "goal", "plan"]:
            self.add_relation(
                Relation(predicate, parameters=[Parameter("argument", None)], query_function=self.common_query)
            )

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

    def explain(self, rules: str, events: list[str]) -> PlanAnalyzer:
        event_memory = EventModule()
        model = Model([event_memory, SameAsModule()])
        analyzer = PlanAnalyzer(model, event_memory)
        for event in events:
            analyzer.justify(
                [Atom(event, JOHN)], SimpleInferenceRuleParser().parse_induction_rules(rules), ModelContext(model)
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
            path.append(node.get_atom().arguments[0][0].predicate)
        return path

    def test_try_next_rule(self):
        """
        The last rule is tried first. It leads nowhere, so the rule above it is used, and nothing remains of the attempt
        """
        analyzer = self.explain(
            """
            goal(get_attention(E1)) => wave(E1).
            plan(call(E1)) => goal(get_attention(E1)).
            shout(E1) => plan(call(E1)).
            shout(E1) => plan(sing(E1)).
            plan(sing(E1)) => goal(entertain(E1)).
            """,
            ["wave", "shout"],
        )
        self.assertEqual(self.get_path(analyzer, "shout"), ["call", "get_attention"])
        # wave, shout, call, get attention
        self.assertEqual(len(analyzer.nodes), 4)

    def test_no_explanation(self):
        analyzer = self.explain(
            """
            shout(E1) => plan(sing(E1)).
            plan(sing(E1)) => goal(entertain(E1)).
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
            shout(E1) => goal(have(C1, E1)).
            goal(have(C1, E1)) => goal(get(C2, E1)).
            goal(get(C1, E1)) => goal(have(C2, E1)).
            """,
            ["shout"],
        )
        self.assertEqual(analyzer.nodes, [])

    def test_goal_of_expected_plan(self):
        """
        An expected plan completes the explanation, but only if its goal can't be explained any further
        """
        rules = "shout(E1) => plan(call(E1)) => goal(get_attention(E1))."

        analyzer = self.explain(rules, ["shout"])
        self.assertEqual(self.get_path(analyzer, "shout"), ["call", "get_attention"])

        # there is a rule for this goal, but it leads nowhere
        analyzer = self.explain(rules + "goal(get_attention(E1)) => goal(be_famous(E1)).", ["shout"])
        self.assertEqual(analyzer.nodes, [])
