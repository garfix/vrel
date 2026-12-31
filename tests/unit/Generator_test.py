import pathlib
import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.InferenceRule import InferenceRule
from vrel.entity.Variable import Variable
from vrel.module.DeductionModule import DeductionModule


class TestGenerator(unittest.TestCase):

    def test_anonymous_variable(self):
        facts = DeductionModule([InferenceRule(Atom("give", "event", "John", "book"), [])])
        generator = BasicGenerator(Model([facts]))
        generator.add_grammar_rules(
            [
                # the `_` in the syntax has nothing to do with the ones in the condition
                {"syn": "phrase(_, E1) -> value(E1) 'gave a' value(E2)", "if": "give(_, E1, E2)"},
                {"syn": "phrase(_, _) -> 'nothing'"},
            ]
        )

        self.assertEqual(generator.generate_node("phrase", ["other", "John"], False), "John gave a book")
        self.assertEqual(generator.generate_node("phrase", ["other", "Mary"], False), "nothing")

    def test_generator(self):

        path = str(pathlib.Path(__file__).parent.resolve()) + "/generator/"

        inferences = DeductionModule()
        inferences.import_rules(path + "inferences.pl")

        model = Model([inferences])

        raw_grammar = [
            {"syn": "s() -> 'OK'", "if": "last_output('ok')"},
            {
                "syn": "s() -> 'The above sentence is impossible'",
                "if": "last_output('impossible')",
            },
            {
                "syn": "s() -> np(E2) vp(E1)",
                "if": "last_output('declarative', E1, Pred, E2, Object)",
            },
            {
                "syn": "s() -> named_number(E1)",
                "if": "last_output('scalar', E1)",
            },
            {"syn": "vp(E1) -> verb(E1) np(E2)", "if": "last_output('declarative', E1, Pred, Subject, E2)"},
            {"syn": "np(E1) -> literal(E2)", "if": "resolve_name(E2, E1)"},
            {
                "syn": "verb(E1) -> 'married'",
                "if": "last_output('declarative', E1, 'marry', Subject, Object)",
            },
            {"syn": "named_number(E1) -> 'one'", "if": "equals(E1, 1)"},
            {"syn": "named_number(E1) -> 'two'", "if": "equals(E1, 2)"},
        ]

        generator = BasicGenerator(model)
        generator.add_grammar_rules(raw_grammar)

        tests = [
            {"atoms": [Atom("out", "ok")], "output": "OK"},
            {
                "atoms": [Atom("out", "impossible")],
                "output": "The above sentence is impossible",
            },
            {
                "atoms": [
                    Atom("out", "declarative", 5, "marry", "10892", "37216"),
                ],
                "output": "Jane married John",
            },
            # {
            #     "atoms": [Atom("last_output", "scalar", 2)],
            #     "output": "two",
            # },
        ]

        solver = Solver(model)

        for test in tests:
            for atom in test["atoms"]:
                solver.solve([atom])
            output = generator.generate_output()
            self.assertEqual(output, test["output"])

    def test_list_of_atoms(self):
        """
        A condition can be used for each of the atoms in a list
        """
        model = Model([DeductionModule()])
        generator = BasicGenerator(model)
        generator.add_grammar_rules(
            [
                {"syn": "s() -> reasons(Reasons)", "if": "last_output('reasons', Reasons)"},
                {
                    "syn": "reasons(Reasons) -> reason(Reasons)",
                    "list_element": Variable("Reasons"),
                    "list_combine": lambda reasons: " and ".join(reasons),
                },
                {"syn": "reason(Reason) -> 'tired'", "if": "Reason = tired(E1)"},
                {"syn": "reason(Reason) -> 'hungry'", "if": "Reason = hungry(E1)"},
            ]
        )

        Solver(model).solve([Atom("out", "reasons", [Atom("hungry", 1), Atom("tired", 1)])])
        self.assertEqual(generator.generate_output(), "hungry and tired")
