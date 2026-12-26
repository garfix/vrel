import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, E3
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.interface.SomeModule import SomeModule
from vrel.module.PronounModule import PronounModule

JOHN = Id("John", "person")
BILL = Id("Bill", "person")
MARY = Id("Mary", "person")


class PersonModule(SomeModule):
    def __init__(self) -> None:
        super().__init__()
        self.add_relation(Relation("male", parameters=[Parameter("id", Id)], query_function=self.male))

    def male(self, arguments: list, context: ExecutionContext) -> list[list]:
        return [[None]] if arguments[0] in [JOHN, BILL] else []


class TestPronounModule(unittest.TestCase):

    def setUp(self):
        self.model = Model([PersonModule(), PronounModule()])
        self.dialog_context = self.model.get_dialog_context()

    def can_use_he(self, id: Id) -> bool:
        atom = Atom("check_pronoun", id, E1, [Atom("male", E1)])
        return len(Solver(self.model).solve([atom])) > 0

    def generate(self, *output) -> str:
        generator = BasicGenerator(self.model)
        generator.add_grammar_rules(
            [
                {
                    "syn": "s() -> sub:name(E1) 'saw' obj:object(E2)",
                    "if": [Atom("last_output", "saw", E1, E2)],
                },
                {
                    "syn": "s() -> sub:name(E1) 'told' 'that' clause(E2) 'to' obj:object(E3)",
                    "if": [Atom("last_output", "told", E1, E2, E3)],
                },
                {"syn": "clause(E1) -> sub:name(E1) 'left'"},
                {"syn": "object(E1) -> 'him'", "if": [Atom("check_pronoun", E1, E2, [Atom("male", E2)])]},
                {"syn": "object(E1) -> name(E1)"},
                {"syn": "name(E1) -> format(E1)", "format": lambda id: id.id},
            ]
        )
        Solver(self.model).solve([Atom("out", *output)])
        return generator.generate_output()

    def test_unknown_entity(self):
        self.assertFalse(self.can_use_he(JOHN))

    def test_features_must_match(self):
        self.dialog_context.update_saliency(MARY, 3)
        self.assertFalse(self.can_use_he(MARY))

    def test_most_salient_entity(self):
        self.dialog_context.update_saliency(JOHN, 3)
        self.dialog_context.update_saliency(BILL, 2)
        self.assertTrue(self.can_use_he(JOHN))
        self.assertFalse(self.can_use_he(BILL))

    def test_subject_is_excluded(self):
        self.dialog_context.update_saliency(JOHN, 3)
        self.dialog_context.update_saliency(BILL, 2)
        self.assertEqual(self.generate("saw", JOHN, BILL), "John saw him")
        self.assertEqual(self.generate("saw", MARY, BILL), "Mary saw Bill")
        self.assertEqual(self.generate("saw", MARY, JOHN), "Mary saw him")

    def test_subject_is_restored_after_nested_clause(self):
        self.dialog_context.update_saliency(JOHN, 3)
        self.dialog_context.update_saliency(BILL, 2)
        self.assertEqual(self.generate("told", JOHN, MARY, BILL), "John told that Mary left to him")

    def test_entity_that_is_no_longer_salient(self):
        self.dialog_context.update_saliency(JOHN, 3)
        for _ in range(5):
            self.dialog_context.decay_saliency()
        self.assertFalse(self.can_use_he(JOHN))
