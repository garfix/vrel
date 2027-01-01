import sqlite3
import unittest

from vrel.core.Model import Model
from vrel.core.constants import E1, E2, _
from vrel.data_source.Sqlite3DataSource import Sqlite3DataSource
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.InferenceRule import InferenceRule
from vrel.entity.Variable import Variable
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Situation import Situation
from vrel.interface.SomeDataSource import SomeDataSource
from vrel.core.Solver import Solver
from vrel.interface.SomeModule import SomeModule
from vrel.module.DeductionModule import DeductionModule
from vrel.entity.ExecutionContext import ExecutionContext


class SimpleModule(SomeModule):
    def __init__(self, data_source: SomeDataSource) -> None:
        super().__init__()
        self.data_source = data_source
        self.add_relation(Relation("river", parameters=[Parameter("id", "entity")], query_function=self.simple_entity))
        self.add_relation(
            Relation("country", parameters=[Parameter("id", "entity")], query_function=self.simple_entity)
        )
        self.add_relation(
            Relation(
                "contains",
                parameters=[Parameter("country", "entity"), Parameter("river", "entity")],
                query_function=self.contains,
            )
        )
        self.add_relation(
            Relation(
                "number_of",
                parameters=[Parameter("id1", "entity"), Parameter("number", int)],
                query_function=self.number_of,
            )
        )

    def simple_entity(self, arguments: list, context: ExecutionContext) -> list[list]:
        out_values = self.select(context.relation, ["id"], arguments)
        return out_values

    def contains(self, arguments: list, context: ExecutionContext) -> list[list]:
        out_values = self.select(context.relation, ["country", "river"], arguments)
        return out_values

    def number_of(self, arguments: list, context: ExecutionContext) -> list[list]:
        if arguments[1] == 2:
            out_values = [[None, 2]]
        else:
            out_values = []
        return out_values


class CountingModule(SimpleModule):
    """Counts the number of times that `contains` is called"""

    def __init__(self, data_source: SomeDataSource) -> None:
        super().__init__(data_source)
        self.count = 0

    def contains(self, arguments: list, context: ExecutionContext) -> list[list]:
        self.count += 1
        return super().contains(arguments, context)


class TestSolver(unittest.TestCase):

    def test_solver(self):

        connection = sqlite3.connect(":memory:")
        cursor = connection.cursor()
        data_source = Sqlite3DataSource(connection)

        # note: same entity may have multiple names
        cursor.execute("CREATE TABLE river (id TEXT)")
        cursor.execute("CREATE TABLE country (id TEXT)")
        cursor.execute("CREATE TABLE contains (country TEXT, river TEXT)")

        data_source.insert("river", ["id"], ["amazon"])
        data_source.insert("river", ["id"], ["brahmaputra"])

        data_source.insert("country", ["id"], ["brasil"])
        data_source.insert("country", ["id"], ["india"])

        data_source.insert("contains", ["country", "river"], ["brasil", "amazon"])
        data_source.insert("contains", ["country", "river"], ["india", "brahmaputra"])

        model = Model([SimpleModule(data_source)])
        solver = Solver(model)

        tests = [
            [[Atom("river", E1)], [{"E1": Id("amazon", "entity")}, {"E1": Id("brahmaputra", "entity")}]],
            [[Atom("river", E1), Atom("contains", "india", E1)], [{"E1": Id("brahmaputra", "entity")}]],
            [
                [Atom("contains", E1, E2), Atom("country", E1)],
                [
                    {"E1": Id("brasil", "entity"), "E2": Id("amazon", "entity")},
                    {"E1": Id("india", "entity"), "E2": Id("brahmaputra", "entity")},
                ],
            ],
            [[Atom("contains", E1, E1)], []],
            # number_of returns 2; this doesn't match 3
            [[Atom("number_of", "river", 3)], []],
            # number_of returns 2; and it matches
            [[Atom("number_of", "river", 2)], [{}]],
            # unification
            [
                [Atom("$unification", E2, E1), Atom("river", E1), Atom("contains", "india", E2)],
                [{"E1": Id("brahmaputra", "entity"), "E2": Variable("E1")}],
            ],
        ]

        for test in tests:
            question, answer = test
            result = solver.solve(question)
            self.assertEqual(answer, result)

    def test_find_first(self):

        connection = sqlite3.connect(":memory:")
        cursor = connection.cursor()
        data_source = Sqlite3DataSource(connection)

        cursor.execute("CREATE TABLE river (id TEXT)")
        cursor.execute("CREATE TABLE contains (country TEXT, river TEXT)")

        for river in ["amazon", "brahmaputra", "ganges"]:
            data_source.insert("river", ["id"], [river])

        data_source.insert("contains", ["country", "river"], ["india", "brahmaputra"])
        data_source.insert("contains", ["country", "river"], ["india", "ganges"])

        module = CountingModule(data_source)
        solver = Solver(Model([module]))

        indian_river = [Atom("river", E1), Atom("contains", "india", E1)]
        brahmaputra = Id("brahmaputra", "entity")
        ganges = Id("ganges", "entity")

        # each test: atoms, binding, result, the number of times that `contains` is called
        tests = [
            # the amazon is not in India, the brahmaputra is, the ganges is not tried
            [indian_river, {}, {"E1": brahmaputra}, 2],
            # the binding is used
            [indian_river, {"E1": ganges}, {"E1": ganges}, 1],
            # no result: all rivers are tried
            [[Atom("river", E1), Atom("contains", "brasil", E1)], {}, None, 3],
            # no atoms: nothing can fail
            [[], {"E1": ganges}, {"E1": ganges}, 0],
            # `scope` and `not` only need the first result
            [[Atom("scope", indian_river)], {}, {}, 2],
            [[Atom("not", indian_river)], {}, None, 2],
        ]

        for atoms, binding, expected, expected_count in tests:
            with self.subTest(atoms=str(atoms), binding=str(binding)):
                module.count = 0
                self.assertEqual(expected, solver.find_first(atoms, binding))
                self.assertEqual(expected_count, module.count)

    def test_anonymous_variable(self):
        facts = [
            InferenceRule(Atom("give", "Mary", "John", "book"), []),
            InferenceRule(Atom("give", "Bill", "Bill", "pen"), []),
        ]
        rules = [
            InferenceRule(Atom("receiver", E1), [Atom("give", _, E1, _)]),
            InferenceRule(Atom("anything", _, _), []),
        ]
        solver = Solver(Model([DeductionModule(facts + rules)]))

        # each `_` can be something else, and is not a part of the result
        self.assertEqual(solver.solve([Atom("give", _, _, E1)]), [{"E1": "book"}, {"E1": "pen"}])
        self.assertEqual(
            solver.solve([Atom("give", _, E1, "book"), Atom("give", _, _, E2)]),
            [{"E1": "John", "E2": "book"}, {"E1": "John", "E2": "pen"}],
        )
        # a normal variable is the same everywhere
        self.assertEqual(solver.solve([Atom("give", E1, E1, _)]), [{"E1": "Bill"}])

        # in a rule
        self.assertEqual(solver.solve([Atom("receiver", E1)]), [{"E1": "John"}, {"E1": "Bill"}])
        self.assertEqual(solver.solve([Atom("receiver", _)]), [{}])
        self.assertEqual(solver.solve([Atom("anything", 1, 2)]), [{}])

    def test_situation(self):
        connection = sqlite3.connect(":memory:")
        cursor = connection.cursor()
        data_source = Sqlite3DataSource(connection)
        cursor.execute("CREATE TABLE river (id TEXT)")
        cursor.execute("CREATE TABLE contains (country TEXT, river TEXT)")
        data_source.insert("river", ["id"], ["amazon"])
        data_source.insert("contains", ["country", "river"], ["brasil", "amazon"])

        facts = SimpleModule(data_source)
        rules = DeductionModule(
            [
                InferenceRule(Atom("wet", E1), [Atom("contains", E1, E2), Atom("river", E2)]),
                InferenceRule(Atom("dry", E1), [Atom("not", [Atom("contains", E1, _)])]),
            ]
        )
        model = Model([facts, rules])
        ganges = [Atom("river", "ganges"), Atom("contains", "india", "ganges")]
        solver = Solver(model, situation=Situation(ganges, [facts]))

        # only the facts of the situation are true
        self.assertEqual(solver.solve([Atom("river", E1)]), [{"E1": "ganges"}])
        self.assertEqual(solver.solve([Atom("contains", "brasil", E1)]), [])
        # the rules still apply, also to atoms inside other atoms
        self.assertEqual(solver.solve([Atom("wet", E1)]), [{"E1": "india"}])
        self.assertEqual(solver.solve([Atom("dry", "india")]), [])
        self.assertEqual(solver.solve([Atom("dry", "brasil")]), [{}])
        # nothing is true
        self.assertEqual(Solver(model, situation=Situation([], [facts])).solve([Atom("river", E1)]), [])

        # the stored facts have not changed
        self.assertEqual(Solver(model).solve([Atom("river", E1)]), [{"E1": Id("amazon", "entity")}])
