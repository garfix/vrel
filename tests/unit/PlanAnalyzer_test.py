import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.PlanNode import PlanNode

JOHN = Id("John", "person")
STORE = Id("store", "place")
HE = Id("he", "entity")
THERE = Id("there", "entity")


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
        model = Model([event_memory, SameAsModule()])
        self.analyzer = PlanAnalyzer(model, event_memory)
        self.context = ExecutionContext(None, Solver(model), model, None)
        self.rule_plan = [Atom("walk", Variable("E1"), Variable("E2"))]
        self.result = {"E1": JOHN, "E2": STORE}

    def test_plan_match_recognized_plan(self):
        node = PlanNode(1, Atom("walk", JOHN, STORE))
        node.recognize()
        self.assertEqual(self.analyzer.plan_match(node, self.rule_plan, {}, self.context), self.result)

    def test_plan_match_expected_plan(self):
        node = PlanNode(1, Atom("walk", JOHN, STORE))
        self.assertEqual(self.analyzer.plan_match(node, self.rule_plan, {}, self.context), self.result)

    def test_plan_match_unknown_plan(self):
        # an unknown plan can be any plan
        node = PlanNode(1, None)
        self.assertEqual(self.analyzer.plan_match(node, self.rule_plan, {}, self.context), {})

    def test_plan_match_no_match(self):
        self.assertIsNone(self.analyzer.plan_match(PlanNode(1, Atom("drive", JOHN, STORE)), self.rule_plan, {}, self.context))

    def test_plan_match_later_match(self):
        """
        "he" told John something, so he is not John; it's the second match that is possible
        """
        self.analyzer.dialog = [Atom("tell", Id("event", "entity"), HE, JOHN)]
        bill = Id("Bill", "person")
        node = PlanNode(1, Atom("walk", JOHN, STORE))
        atoms = [Atom("walk", JOHN, STORE), Atom("walk", bill, STORE)]

        self.assertIsNone(self.analyzer.plan_match(node, self.rule_plan, {"E1": HE}, self.context))
        match = self.analyzer.find_match(self.rule_plan, atoms, {"E1": HE}, self.context)
        self.assertEqual(match, {"E1": bill, "E2": STORE})

    def test_find_identities(self):
        """
        John walks to the store = he walks there, if he is John, and "there" is the store
        """
        walk1, walk2 = [Atom("walk", JOHN, STORE)], [Atom("walk", HE, THERE)]
        binding1, binding2 = self.analyzer.find_identities(walk1, walk2, self.context)
        self.assertEqual(list(binding1.values()), [JOHN, STORE])
        self.assertEqual(list(binding2.values()), [HE, THERE])

        # another action
        self.assertIsNone(self.analyzer.find_identities(walk1, [Atom("drive", HE, THERE)], self.context))

        # "he" told John something, so he is not John
        self.analyzer.dialog = [Atom("tell", Id("event", "entity"), HE, JOHN)]
        self.assertIsNone(self.analyzer.find_identities(walk1, walk2, self.context))

    def test_find_identities_of_repeated_id(self):
        """
        The same id twice: all ids that are linked to it are the same entity
        """
        bindings = self.analyzer.find_identities([Atom("walk", JOHN, JOHN)], [Atom("walk", HE, THERE)], self.context)
        pairs = [[bindings[0][name], bindings[1][name]] for name in bindings[0]]
        self.assertEqual(pairs, [[JOHN, HE], [HE, THERE]])
