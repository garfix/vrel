import unittest

from vrel.core.Model import Model
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.PlanNode import PlanNode

JOHN = Id("John", "person")
STORE = Id("store", "place")


class ActionModule(PlainReadWriteModule):
    def __init__(self) -> None:
        super().__init__()
        for predicate in ["walk", "drive"]:
            self.add_relation(
                Relation(
                    predicate,
                    parameters=[Parameter("actor", Id), Parameter("destination", Id)],
                    query_function=self.common_query,
                )
            )

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.query(context.relation, arguments)


class TestPlanAnalyzer(unittest.TestCase):

    def setUp(self):
        event_memory = ActionModule()
        self.analyzer = PlanAnalyzer(Model([event_memory]), event_memory)
        self.rule_plan = [Atom("walk", Variable("E1"), Variable("E2"))]
        self.result = {"E1": JOHN, "E2": STORE}

    def test_plan_match_recognized_plan(self):
        node = PlanNode(1, Atom("walk", JOHN, STORE))
        self.assertEqual(self.analyzer.plan_match(node, self.rule_plan, {}), self.result)

    def test_plan_match_expected_plan(self):
        node = PlanNode(1, Atom("walk", JOHN, STORE), is_expected=True)
        self.assertEqual(self.analyzer.plan_match(node, self.rule_plan, {}), self.result)

    def test_plan_match_unknown_plan(self):
        # an unknown plan can be any plan
        node = PlanNode(1, None, is_expected=True)
        self.assertEqual(self.analyzer.plan_match(node, self.rule_plan, {}), {})

    def test_plan_match_no_match(self):
        self.assertIsNone(self.analyzer.plan_match(PlanNode(1, Atom("drive", JOHN, STORE)), self.rule_plan, {}))
