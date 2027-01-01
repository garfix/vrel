import sqlite3
import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.data_source.Sqlite3DataSource import Sqlite3DataSource
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeModule import SomeModule
from vrel.module.DeductionModule import DeductionModule
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.SameAsModule import SameAsModule

MARY = Id("Mary", "person")
SHE = Id("she", "entity")
JOHN = Id("John", "person")
GAME = Id("game", "entity")
IT = Id("it", "entity")
X = Variable("X")

RULES = """
    fan(E1) :- like(E1, E1).
    has(E1, E2) :- own(E1, E2).
"""


class StoryModule(PlainReadWriteModule):
    """
    Keeps the facts in memory, and counts the queries
    """

    def __init__(self):
        super().__init__()
        self.query_count = 0
        for predicate in ["plan", "like", "own"]:
            self.add_relation(Relation(predicate, parameters=[], query_function=self.common_query))

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        self.query_count += 1
        return self.query(context.relation, arguments)


class PersonModule(SomeModule):
    """
    Keeps the facts in a database
    """

    def __init__(self):
        super().__init__()
        connection = sqlite3.connect(":memory:")
        connection.cursor().execute("CREATE TABLE age (id TEXT, years INTEGER)")
        connection.cursor().execute("INSERT INTO age VALUES ('Mary', 30)")
        self.data_source = Sqlite3DataSource(connection)
        self.add_relation(
            Relation(
                "age",
                parameters=[Parameter("id", "person"), Parameter("years", int)],
                query_function=self.common_query,
            )
        )

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.select(context.relation, context.relation.get_parameter_names(), arguments)


class TestIdentity(unittest.TestCase):
    """
    Mary = she, the game = it
    """

    def setUp(self):
        self.story = StoryModule()
        self.story.add_atom(Atom("plan", [Atom("watch", MARY, GAME)]))
        self.story.add_atom(Atom("like", MARY, SHE))
        self.story.add_atom(Atom("own", MARY, GAME))

        rules = DeductionModule(SimpleInferenceRuleParser().parse_rules(RULES))
        self.same_as = SameAsModule()
        self.solver = Solver(Model([self.story, PersonModule(), rules, self.same_as]))
        self.solver.solve([Atom("store", [Atom("same_as", MARY, SHE)])])
        self.solver.solve([Atom("store", [Atom("same_as", GAME, IT)])])

    def test_argument(self):
        self.assertEqual(self.solver.solve([Atom("own", SHE, X)]), [{"X": GAME}])
        self.assertEqual(self.solver.solve([Atom("own", SHE, IT)]), [{}])
        self.assertEqual(self.solver.solve([Atom("own", JOHN, X)]), [])

    def test_nested_atom(self):
        self.assertEqual(self.solver.solve([Atom("plan", [Atom("watch", SHE, X)])]), [{"X": GAME}])
        self.assertEqual(self.solver.solve([Atom("plan", [Atom("watch", SHE, IT)])]), [{}])
        self.assertEqual(self.solver.solve([Atom("plan", [Atom("watch", JOHN, X)])]), [])

    def test_repeated_variable(self):
        """
        like(E1, E1): Mary likes herself, although the fact has two different ids
        """
        self.assertEqual(self.solver.solve([Atom("fan", SHE)]), [{}])
        self.assertEqual(len(self.solver.solve([Atom("fan", X)])), 1)
        self.assertEqual(self.solver.solve([Atom("fan", JOHN)]), [])

    def test_rule_is_tried_once(self):
        """
        Two entities with two ids each: this doesn't lead to more queries
        """
        self.assertEqual(self.solver.solve([Atom("has", SHE, IT)]), [{}])
        self.assertEqual(self.story.query_count, 1)

    def test_data_source(self):
        """
        The database only knows the id "Mary"
        """
        self.assertEqual(self.solver.solve([Atom("age", SHE, X)]), [{"X": 30}])
        self.assertEqual(self.solver.solve([Atom("age", JOHN, X)]), [])

    def test_equals(self):
        self.assertEqual(len(self.solver.solve([Atom("equals", MARY, SHE)])), 1)
        self.assertEqual(len(self.solver.solve([Atom("equals", MARY, JOHN)])), 0)

    def test_not_equals(self):
        self.assertEqual(len(self.solver.solve([Atom("not_equals", MARY, SHE)])), 0)
        self.assertEqual(len(self.solver.solve([Atom("not_equals", MARY, JOHN)])), 1)

    def test_same_as_with_variable(self):
        """
        The other ids of the entity, in both directions, and also the ones that are linked via another id
        """
        her = Id("her", "entity")
        self.assertEqual(self.solver.solve([Atom("same_as", MARY, X)]), [{"X": SHE}])
        self.assertEqual(self.solver.solve([Atom("same_as", X, MARY)]), [{"X": SHE}])
        self.assertEqual(self.solver.solve([Atom("same_as", JOHN, X)]), [])

        # a new identity is known immediately
        self.solver.solve([Atom("store", [Atom("same_as", SHE, her)])])
        self.assertCountEqual(self.solver.solve([Atom("same_as", MARY, X)]), [{"X": SHE}, {"X": her}])
        self.assertCountEqual(self.solver.solve([Atom("same_as", X, her)]), [{"X": MARY}, {"X": SHE}])
        self.assertEqual(self.solver.solve([Atom("same_as", MARY, her)]), [{}])

    def test_same_as_with_two_variables(self):
        """
        Mary = she and she = her are stored, so Mary = her is also a result
        """
        her = Id("her", "entity")
        self.solver.solve([Atom("store", [Atom("same_as", SHE, her)])])
        pairs = [(MARY, SHE), (MARY, her), (SHE, her), (GAME, IT)]
        expected = [{"X": id1, "Y": id2} for id1, id2 in pairs] + [{"X": id2, "Y": id1} for id1, id2 in pairs]
        self.assertCountEqual(self.solver.solve([Atom("same_as", X, Variable("Y"))]), expected)

    def test_clear(self):
        self.assertEqual(self.solver.solve([Atom("same_as", MARY, SHE)]), [{}])
        self.same_as.clear()
        self.assertEqual(self.solver.solve([Atom("same_as", MARY, SHE)]), [])

    def test_unification(self):
        plan1, plan2 = [Atom("watch", MARY, GAME)], [Atom("watch", SHE, IT)]
        self.assertEqual(len(self.solver.solve([Atom("$unification", plan1, plan2)])), 1)
        self.assertEqual(len(self.solver.solve([Atom("$unification", plan1, [Atom("watch", JOHN, IT)])])), 0)
