import pathlib
import tempfile
import unittest

from vrel.core.constants import DISJUNCTION, E1, E2
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.Variable import Variable
from vrel.module.DeductionModule import DeductionModule
from vrel.module.InductionModule import InductionModule
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.InferenceRule import InferenceRule


class TestDSL(unittest.TestCase):

    def test_dsl(self):
        parser = SimpleInferenceRuleParser()

        tests = [
            ["river('amazon').", [InferenceRule(Atom("river", "amazon"), [])]],
            # id
            [
                "river(`river:amazon`).",
                [InferenceRule(Atom("river", Id("amazon", "river")), [])],
            ],
            # with comment
            [
                "river('amazon')\n\t#remark\n.",
                [InferenceRule(Atom("river", "amazon"), [])],
            ],
            [
                "mountain('Dante\\'s peak').",
                [InferenceRule(Atom("mountain", "Dante's peak"), [])],
            ],
            [
                'person("Robert \\"Bobby\\" Brown").',
                [InferenceRule(Atom("person", 'Robert "Bobby" Brown'), [])],
            ],
            [
                "river().",
                [
                    InferenceRule(
                        Atom(
                            "river",
                        ),
                        [],
                    )
                ],
            ],
            [
                "population('france', 43).",
                [InferenceRule(Atom("population", "france", 43), [])],
            ],
            [
                "constant('pi', 3.14159265359).",
                [InferenceRule(Atom("constant", "pi", 3.14159265359), [])],
            ],
            [
                "father(E1, E2) :- parent(E1, E2), father(E1).",
                [
                    InferenceRule(
                        Atom("father", Variable("E1"), Variable("E2")),
                        [
                            Atom("parent", Variable("E1"), Variable("E2")),
                            Atom("father", Variable("E1")),
                        ],
                    )
                ],
            ],
            [
                "childless(E1) :- not(parent(E1, E2)).",
                [
                    InferenceRule(
                        Atom("childless", Variable("E1")),
                        [Atom("not", [Atom("parent", Variable("E1"), Variable("E2"))])],
                    )
                ],
            ],
            # grouped atoms with parenthesis
            [
                "switch(E1) :- or((a(1), b(2)), (c(3), d(4))).",
                [
                    InferenceRule(
                        Atom("switch", Variable("E1")),
                        [
                            Atom(
                                "or",
                                [Atom("a", 1), Atom("b", 2)],
                                [Atom("c", 3), Atom("d", 4)],
                            )
                        ],
                    )
                ],
            ],
            [
                "switch(E1) :- (a(1), b(2) ; c(3), d(4)).",
                [
                    InferenceRule(
                        Atom("switch", Variable("E1")),
                        [
                            Atom(
                                DISJUNCTION,
                                [
                                    [Atom("a", 1), Atom("b", 2)],
                                    [Atom("c", 3), Atom("d", 4)],
                                ],
                            )
                        ],
                    )
                ],
            ],
            [
                "switch(E1) :- (a(1), b(2) ; c(3), d(4) ; c(5), d(6)).",
                [
                    InferenceRule(
                        Atom("switch", Variable("E1")),
                        [
                            Atom(
                                DISJUNCTION,
                                [
                                    [Atom("a", 1), Atom("b", 2)],
                                    [Atom("c", 3), Atom("d", 4)],
                                    [Atom("c", 5), Atom("d", 6)],
                                ],
                            )
                        ],
                    )
                ],
            ],
            # unification
            [
                "pred(X) :- X = 2.",
                [
                    InferenceRule(
                        Atom("pred", Variable("X")),
                        [Atom("$unification", Variable("X"), 2)],
                    )
                ],
            ],
            [
                "pred(X) :- X = pred2(A).",
                [
                    InferenceRule(
                        Atom("pred", Variable("X")),
                        [
                            Atom(
                                "$unification",
                                Variable("X"),
                                [Atom("pred2", Variable("A"))],
                            )
                        ],
                    )
                ],
            ],
            [
                "pred(X) :- pred2(A) = X.",
                [
                    InferenceRule(
                        Atom("pred", Variable("X")),
                        [
                            Atom(
                                "$unification",
                                [Atom("pred2", Variable("A"))],
                                Variable("X"),
                            )
                        ],
                    )
                ],
            ],
            [
                "father(parent(E1, E2), E2).",
                [
                    InferenceRule(
                        Atom("father", [Atom("parent", Variable("E1"), Variable("E2"))], Variable("E2")),
                        [],
                    )
                ],
            ],
        ]

        for test in tests:
            question, answer = test
            rules = parser.parse_rules(question)
            self.assertEqual(answer, rules)

    def test_anonymous_variable(self):
        parser = SimpleInferenceRuleParser()

        # each `_` is a different variable
        (rule,) = parser.parse_rules("childless(_, E1) :- not(parent(_, E1)).")
        first, person = rule.head.arguments
        second = rule.body[0].arguments[0][0].arguments[0]
        self.assertEqual(person, E1)
        self.assertIsInstance(first, Variable)
        self.assertIsInstance(second, Variable)
        self.assertNotEqual(first, second)

        (rule,) = parser.parse_induction_rules("get(_, E1) => plan(take(_, E1)).")
        self.assertNotEqual(rule.antecedent[0].arguments[0], rule.consequent[0].arguments[0][0].arguments[0])

        (atom,) = parser.parse_condition("give(_, _, E1)")
        self.assertEqual(len(set(variable.name for variable in atom.arguments)), 3)

    def test_condition(self):
        parser = SimpleInferenceRuleParser()

        tests = [
            ["last_output('ok')", [Atom("last_output", "ok")]],
            # zero and the empty string are values too
            ["count(E1, 0)", [Atom("count", E1, 0)]],
            ["value('')", [Atom("value", "")]],
            ["E1 = 0", [Atom("$unification", E1, 0)]],
            # comment at the end of the text
            ["a(1) # remark", [Atom("a", 1)]],
            # several lines
            [
                """
                    a(E1),
                    E1 = b(E2)
                """,
                [Atom("a", E1), Atom("$unification", E1, [Atom("b", E2)])],
            ],
            # a comma separates arguments, also if they are atoms
            ["a(b(E1), c(E2))", [Atom("a", [Atom("b", E1)], [Atom("c", E2)])]],
            ["a(b(E1), 1, c(E2))", [Atom("a", [Atom("b", E1)], 1, [Atom("c", E2)])]],
            # brackets make several atoms a single argument
            ["a(E1, (b(E1), c(E2)))", [Atom("a", E1, [Atom("b", E1), Atom("c", E2)])]],
            ["a((b(E1), c(E2)), d(E1))", [Atom("a", [Atom("b", E1), Atom("c", E2)], [Atom("d", E1)])]],
        ]

        for text, atoms in tests:
            with self.subTest(text):
                self.assertEqual(parser.parse_condition(text), atoms)

    def test_condition_errors(self):
        parser = SimpleInferenceRuleParser()

        tests = [
            # no atoms
            ["", "Could not parse condition"],
            # text is left over
            ["a(1) b(2)", "Could not parse condition"],
            ["a(1),", "Could not parse condition"],
            ["a(1).", "Could not parse condition"],
            # unknown characters
            ["a(-1)", "Unexpected character '-'"],
            ["a('b)", "Unexpected character"],
        ]

        for text, message in tests:
            with self.subTest(text):
                with self.assertRaisesRegex(Exception, message):
                    parser.parse_condition(text)

    def test_condition_inside_plan_or_goal(self):
        parser = SimpleInferenceRuleParser()
        known = "a(E1) => plan(b(E1)).\n\n"

        for rule, predicate in [
            ("plan(read(E1, E2), guide(E2)) => goal(E1, know(E1)).", "plan"),
            ("goal(E1, have(E1, E2), book(E2)) => plan(read(E1, E2)).", "goal"),
            ("goal(E1, have(E1)) => plan(read(E1, E2), guide(E2)) => goal(E1, know(E1)).", "plan"),
            ("a(E1)\n    => goal(E1, have(E1, E2), book(E2)).", "goal"),
            ("plan((read(E1, E2), guide(E2))) => goal(E1, know(E1)).", "plan"),
        ]:
            with self.subTest(rule):
                with self.assertRaisesRegex(Exception, f"inside {predicate}\\(\\), in the rule that starts on line 3"):
                    parser.parse_induction_rules(known + rule)

        # these are fine
        for rule in [
            "plan(read(E1, E2)), guide(E2) => goal(E1, know(E1, location('restaurant'))).",
            "goal(E1, be_near(E1, E2)) => plan() => goal(E1, not(hurt(E1))).",
        ]:
            self.assertEqual(len(parser.parse_induction_rules(rule)), 1)

    def test_error_location(self):
        parser = SimpleInferenceRuleParser()

        tests = [
            # missing period
            ["a(1).\nb(2)\nc(3).", "rule that starts on line 2"],
            # missing parenthesis; comments and empty lines count
            ["a(1).\n# remark\n\nb(E1) :-\n    c(E1),\n    d(E1.\n", "rule that starts on line 4"],
            # missing quote; a string can't contain a line break
            ["a(1).\nb('one).\nc('two').", "Unexpected character ''' on line 2: 'one"],
            ['a(1).\nb("one).\nc("two").', "Unexpected character '\"' on line 2: \"one"],
            # unknown character
            ["a(1).\nb(E1) :-\n    c(-1).\nd(1).", "Unexpected character '-' on line 3: -1\\)\\.$"],
        ]

        for text, message in tests:
            with self.subTest(text):
                with self.assertRaisesRegex(Exception, message):
                    parser.parse_rules(text)

        with self.assertRaisesRegex(Exception, "rule that starts on line 2"):
            parser.parse_induction_rules("a(1) => b(1).\na(2) => .")

    def test_error_in_file(self):
        inductions = InductionModule(PlainReadWriteModule(), [])

        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "rules.pl"

            for import_rules in [
                DeductionModule().import_rules,
                inductions.import_fact_induction_rules,
                inductions.import_plan_analyzer_rules,
            ]:
                for text in ["\na(E1) b(E1).", "\na(-1)."]:
                    path.write_text(text)
                    # the path may be a string or a Path
                    for file in [path, str(path)]:
                        with self.assertRaisesRegex(Exception, "on line 2 of .*rules.pl"):
                            import_rules(file)
