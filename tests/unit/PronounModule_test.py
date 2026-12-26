import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, E3
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Reference import Reference
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.interface.SomeModule import SomeModule
from vrel.module.PronounModule import PronounModule
from vrel.module.SameAsModule import SameAsModule
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor

JOHN = Id("John", "person")
BILL = Id("Bill", "person")
MARY = Id("Mary", "person")


class PersonModule(SomeModule):
    def __init__(self) -> None:
        super().__init__()
        self.add_relation(
            Relation(
                "resolve_name",
                parameters=[Parameter("id", Id), Parameter("name", str)],
                query_function=self.resolve_name,
            )
        )
        self.add_relation(Relation("male", parameters=[Parameter("id", Id)], query_function=self.male))

    def resolve_name(self, arguments: list, context: ExecutionContext) -> list[list]:
        return [[Id(arguments[1], "person"), None]]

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
                {
                    "syn": "s() -> sub:name(E1) 'asked' obj:object(E2) 'to' tell(E2, E1)",
                    "if": [Atom("last_output", "asked", E1, E2)],
                },
                {"syn": "tell(sub:E1, E2) -> 'tell' obj:object(E2)"},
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

    def test_implied_subject(self):
        self.dialog_context.update_saliency(JOHN, 3)
        self.dialog_context.update_saliency(BILL, 2)
        self.assertEqual(self.generate("asked", JOHN, BILL), "John asked him to tell him")

    def test_read_pronoun_that_refers_to_a_name(self):
        same_as = SameAsModule()
        model = Model([PersonModule(), same_as, PronounModule()])
        parser = BasicParser()
        parser.add_grammar_rules(
            [
                {"syn": "s() -> sub:np(E1) 'left'", "sem": lambda np: Atom("resolve_anaphora", [np])},
                {
                    "syn": "np(E1) -> 'he'",
                    "sem": lambda: Atom("male", E1),
                    "ref": Reference(E1, E2, [Atom("male", E2)]),
                },
                {"syn": "np(E1) -> /[A-Z]\\w+/", "sem": lambda token: Atom("name", E1, token)},
            ]
        )
        system = BasicSystem(model=model, parser=parser, composer=SemanticComposer(), executor=AtomExecutor())
        system.enter(SentenceRequest("Mary left"))
        system.enter(SentenceRequest("John left"))
        system.enter(SentenceRequest("he left"))

        self.assertEqual(len(same_as.get_same_as(JOHN)), 2)
        self.assertEqual(len(same_as.get_same_as(MARY)), 1)

    def test_entity_that_is_no_longer_salient(self):
        self.dialog_context.update_saliency(JOHN, 3)
        for _ in range(5):
            self.dialog_context.decay_saliency()
        self.assertFalse(self.can_use_he(JOHN))
