import sqlite3
import unittest

from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, E3, COMBINED, SEPARATE
from vrel.data_source.Sqlite3DataSource import Sqlite3DataSource
from vrel.entity.Atom import Atom
from vrel.entity.InferenceRule import InferenceRule
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeDataSource import SomeDataSource
from vrel.interface.SomeModule import SomeModule
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.module.DeductionModule import DeductionModule
from vrel.module.transform.query import make_query
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor
from vrel.entity.ExecutionContext import ExecutionContext


class SimpleModule(SomeModule):
    ds: SomeDataSource

    def __init__(self, data_source: SomeDataSource) -> None:
        super().__init__()
        self.ds = data_source
        self.add_relation(
            Relation(
                "parent", parameters=[Parameter("parent", None), Parameter("child", None)], query_function=self.parent
            )
        )
        self.add_relation(Relation("child", parameters=[Parameter("id", int)], query_function=self.child))
        self.add_relation(
            Relation("have", parameters=[Parameter("parent", None), Parameter("child", None)], query_function=self.have)
        )

    def parent(self, arguments: list, context: ExecutionContext) -> list[list]:
        out_values = self.ds.select("has_child", ["parent"], arguments)
        return out_values

    def child(self, arguments: list, context: ExecutionContext) -> list[list]:
        out_values = self.ds.select("has_child", ["child"], arguments)
        return out_values

    def have(self, arguments: list, context: ExecutionContext) -> list[list]:
        out_values = self.ds.select("has_child", ["parent", "child"], arguments)
        return out_values


class TestQuantification(unittest.TestCase):

    def test_quantification(self):

        connection = sqlite3.connect(":memory:")
        cursor = connection.cursor()
        data_source = Sqlite3DataSource(connection)

        # note: same entity may have multiple names
        cursor.execute("CREATE TABLE has_child (parent TEXT, child TEXT)")

        data_source.insert("has_child", ["parent", "child"], ["mary", "lucy"])
        data_source.insert("has_child", ["parent", "child"], ["mary", "bonny"])
        data_source.insert("has_child", ["parent", "child"], ["barbara", "john"])
        data_source.insert("has_child", ["parent", "child"], ["barbara", "chuck"])
        data_source.insert("has_child", ["parent", "child"], ["william", "oswald"])
        data_source.insert("has_child", ["parent", "child"], ["william", "bertrand"])

        Query = Variable("query")

        model = Model([SimpleModule(data_source)])

        simple_grammar = [
            {
                "syn": "s() -> np(E1) verb(E1, E2) np(E2)",
                # the subject is added last, because it has the widest scope
                "sem": lambda np1, verb, np2: Atom(
                    "exec",
                    [
                        Atom("create_query", [Atom(verb, E1, E2).mod(np2).mod(np1)], Query),
                        Atom("exec", Query),
                    ],
                ),
            },
            {
                "syn": "s() -> np(E1) vp(E1)",
                "sem": lambda np, vp: Atom(
                    "exec",
                    [
                        Atom("create_query", [vp.mod(np)], Query),
                        Atom("print", Query),
                        Atom("exec", Query),
                    ],
                ),
            },
            {"syn": "vp(E1) -> verb2(E1, E2) np(E2)", "sem": lambda verb, np: Atom(verb, E1, E2).mod(np)},
            {"syn": "verb(E1, E2) -> 'has'", "sem": lambda: "have"},
            {"syn": "verb2(E1, E2) -> 'has2'", "sem": lambda: "have"},
            {
                "syn": "np(E1) -> det(E1) nbar(E1)",
                "sem": lambda det, nbar: nbar.with_determiner(det),
            },
            {"syn": "nbar(E1) -> noun(E1)", "sem": lambda noun: noun},
            {
                "syn": "det(E1) -> 'every'",
                "sem": lambda: Atom("det_all", E1, SEPARATE),
            },
            {
                "syn": "det(E1) -> number(E1)",
                "sem": lambda number: Atom("det_equals", E1, COMBINED, number),
            },
            {"syn": "number(D1) -> 'two'", "sem": lambda: 2},
            {"syn": "number(D1) -> 'three'", "sem": lambda: 3},
            {"syn": "noun(E1) -> 'parent'", "sem": lambda: Atom("parent", E1)},
            {"syn": "noun(E1) -> 'children'", "sem": lambda: Atom("child", E1)},
        ]

        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        composer = SemanticComposer()
        executor = AtomExecutor()

        system = BasicSystem(
            model=model,
            parser=parser,
            composer=composer,
            executor=executor,
        )

        request = SentenceRequest("Every parent has two children")
        response = system.enter(request)
        self.assertEqual(len(response.products[0].bindings), 3)

        request = SentenceRequest("Every parent has three children")
        response = system.enter(request)
        self.assertEqual(len(response.products[0].bindings), 0)

        request = SentenceRequest("Every parent has2 two children")
        response = system.enter(request)
        self.assertEqual(len(response.products[0].bindings), 3)

    def test_scope(self):

        # two countries border a sea, andorra only borders a mountain range
        facts = [
            Atom("country", "france"),
            Atom("country", "germany"),
            Atom("country", "andorra"),
            Atom("sea", "atlantic"),
            Atom("sea", "mediterranean"),
            Atom("sea", "baltic"),
            Atom("borders", "france", "atlantic"),
            Atom("borders", "france", "mediterranean"),
            Atom("borders", "germany", "baltic"),
            Atom("borders", "andorra", "pyrenees"),
            Atom("borders", "atlantic", "france"),
            Atom("borders", "mediterranean", "france"),
            Atom("borders", "baltic", "germany"),
            Atom("borders", "pyrenees", "andorra"),
        ]
        solver = Solver(Model([DeductionModule([InferenceRule(fact, []) for fact in facts])]))

        a_country = Atom("country", E1)
        every_country = a_country.with_determiner(Atom("det_all", E1, SEPARATE))
        two_countries = a_country.with_determiner(Atom("det_equals", E1, COMBINED, 2))
        no_country = a_country.with_determiner(Atom("det_none", E1, COMBINED))

        a_sea = Atom("sea", E2)
        every_sea = a_sea.with_determiner(Atom("det_all", E2, SEPARATE))
        two_seas = a_sea.with_determiner(Atom("det_equals", E2, COMBINED, 2))

        that_borders_a_sea = Atom("borders", E1, E3).mod(Atom("sea", E3))

        tests = [
            ["a country borders a sea", a_country, a_sea, True],
            ["every country borders a sea", every_country, a_sea, False],
            ["two countries border a sea", two_countries, a_sea, True],
            ["no country borders a sea", no_country, a_sea, False],
            ["a country borders every sea", a_country, every_sea, False],
            ["a country borders two seas", a_country, two_seas, True],
            ["two countries border two seas", two_countries, two_seas, False],
            ["every country that borders a sea borders a sea", every_country.mod(that_borders_a_sea), a_sea, True],
            [
                "every country that borders a sea borders two seas",
                every_country.mod(that_borders_a_sea),
                two_seas,
                False,
            ],
        ]

        for sentence, subject, object, expected in tests:
            # the subject is added last, in the active and in the passive ("a country is bordered by a sea")
            active = Atom("borders", E1, E2).mod(object).mod(subject)
            passive = Atom("borders", E2, E1).mod(object).mod(subject)
            for voice, molecule in [["active", active], ["passive", passive]]:
                with self.subTest(sentence=sentence, voice=voice):
                    self.assertEqual(expected, len(solver.solve(make_query([molecule]))) > 0)

    def test_order_of_conditions(self):
        """
        A modifier can use a variable of the modifier before it: a country whose population exceeds 50
        """
        facts = [
            Atom("country", "france"),
            Atom("country", "andorra"),
            Atom("population", "france", 68),
            Atom("population", "andorra", 1),
        ]
        solver = Solver(Model([DeductionModule([InferenceRule(fact, []) for fact in facts])]))

        molecule = Atom("country", E1).mod(Atom("population", E1, E2)).mod(Atom("greater_than", E2, 50))
        query = make_query([molecule])

        self.assertEqual(["country", "population", "greater_than"], [atom.predicate for atom in query])
        self.assertEqual([{"E1": "france", "E2": 68}], solver.solve(query))
