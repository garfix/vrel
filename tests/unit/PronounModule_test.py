import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, E3
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.entity.Variable import Variable
from vrel.interface.SomeModule import SomeModule
from vrel.module.PronounModule import PronounModule
from vrel.module.SameAsModule import SameAsModule
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor

JOHN = Id("John", "person")
BILL = Id("Bill", "person")
MIKE = Id("Mike", "person")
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
        return [[None]] if arguments[0] in [JOHN, BILL, MIKE] else []


def join(*phrases) -> list[Atom]:
    atoms = []
    for phrase in phrases:
        atoms.extend(phrase)
    return atoms


def male_pronoun(word: str, reflexive: bool = False) -> dict:
    return {
        "syn": f"pronoun(E1) -> '{word}'",
        "sem": lambda: [Atom("male", E1)],
        "ref": Reference(E1, pronoun=True, reflexive=reflexive),
    }


class TestReadPronouns(unittest.TestCase):
    """
    Tests the examples in docs/techniques/pronouns.md
    """

    def setUp(self):
        self.same_as = SameAsModule()
        model = Model([PersonModule(), self.same_as, PronounModule()])
        self.model = model

        generator = BasicGenerator(model)
        generator.add_grammar_rules(
            [
                {"syn": "s() -> 'OK'", "if": [Atom("last_output", "ok")]},
                {"syn": "s() -> 'Yes,' sub:name(E1)", "if": [Atom("last_output", "yes", E1)]},
                {"syn": "name(E1) -> format(E1)", "format": lambda id: id.id},
            ]
        )

        parser = BasicParser()
        parser.add_grammar_rules(
            [
                {"syn": "s() -> clause()", "sem": lambda clause: Atom("resolve_anaphora", clause, Variable("Resolved"), Variable("Unresolved"))},
                {"syn": "clause() -> sub:np(E1) vp()", "sem": join},
                {"syn": "vp() -> 'was' 'lost'", "sem": join},
                {"syn": "vp() -> 'left'", "sem": join},
                {"syn": "vp() -> 'saw' obj:np(E1)", "sem": join},
                {"syn": "vp() -> 'called' obj:np(E1)", "sem": join},
                {"syn": "vp() -> 'was' 'seen' 'by' obl:np(E1)", "sem": join},
                {"syn": "vp() -> 'was' 'shown' obj:np(E1) 'by' obl:np(E2)", "sem": join},
                {"syn": "vp() -> 'introduced' obj:np(E1) 'to' iobj:np(E2)", "sem": join},
                {"syn": "vp() -> 'said' 'that' clause()", "sem": join},
                {"syn": "vp() -> 'said' 'that' clause() 'to' iobj:np(E1)", "sem": join},
                {"syn": "vp() -> 'asked' obj:np(E1) infinitive(E1)", "sem": join},
                {"syn": "vp() -> 'expected' obj:np(E1) infinitive(E1)", "sem": join},
                {"syn": "clause() -> sub:np(E1) 'promised' obj:np(E2) infinitive(E1)", "sem": join},
                {"syn": "vp() -> 'pulled' 'over' 'to' obl:np(E1)", "sem": join},
                {"syn": "vp() -> 'asked' obj:np(E1) 'where' clause()", "sem": join},
                {"syn": "vp() -> 'was'", "sem": join},
                {"syn": "infinitive(sub:E1) -> 'to' 'win'", "sem": join},
                {"syn": "infinitive(sub:E1) -> 'to' 'help' obj:np(E2)", "sem": join},
                {"syn": "np(E1) -> pronoun(E1)", "sem": join},
                {"syn": "np(E1) -> pronoun(E2) 'car'", "sem": join},
                {"syn": "np(E1) -> /[A-Z]\\w+/", "sem": lambda token: [Atom("name", E1, token)]},
                male_pronoun("he"),
                male_pronoun("him"),
                male_pronoun("his"),
                male_pronoun("himself", reflexive=True),
                {"syn": "np(E1) -> 'a' 'picture' 'of' pronoun(E2)", "sem": join},
            ]
        )

        self.system = BasicSystem(
            model=model,
            parser=parser,
            composer=SemanticComposer(),
            executor=AtomExecutor(),
            output_generator=generator,
        )

    def answer(self, *output) -> str:
        Solver(self.model).solve([Atom("out", *output)])
        return self.system.get_output()

    def read(self, *sentences: str) -> list[str | None]:
        """
        Returns the names of the referents of the pronouns in the last sentence
        """
        for sentence in sentences:
            request = SentenceRequest(sentence)
            self.system.enter(request)

        return self.find_referents(request.semantic_sentence.dialog_parse_tree)

    def find_referents(self, node: ParseTreeNode) -> list[str | None]:
        referents = []
        if node.rule.ref:
            names = [id.id for id in self.same_as.get_same_as(Id(node.rule.ref.id.name, "entity")) if id.type == "person"]
            referents.append(names[0] if names else None)
        for child in node.children:
            referents.extend(self.find_referents(child))
        return referents

    # features

    def test_features_must_be_known(self):
        self.assertEqual(self.read("Mary left", "he left"), [None])
        self.assertEqual(self.read("John left", "Mary left", "he left"), ["John"])

    # saliency

    def test_subject_is_more_salient_than_object(self):
        self.assertEqual(self.read("John saw Bill", "he left"), ["John"])

    def test_passive_subject_is_most_salient(self):
        self.assertEqual(self.read("John was seen by Bill", "he left"), ["John"])

    def test_object_is_more_salient_than_oblique(self):
        self.assertEqual(self.read("Mary was shown John by Bill", "he left"), ["John"])

    def test_topic_remains_salient(self):
        self.assertEqual(self.read("John was lost", "he was lost", "he was lost", "Bill saw him", "he left"), ["John"])

    def test_new_topic(self):
        self.assertEqual(self.read("John was lost", "Bill left", "he left"), ["Bill"])

    def test_old_mentions_are_forgotten(self):
        self.assertEqual(self.read("John left", "Mary left", "Mary left", "Mary left", "he left"), ["John"])
        self.setUp()
        self.assertEqual(
            self.read("John left", "Mary left", "Mary left", "Mary left", "Mary left", "he left"), [None]
        )

    # the sentences of the system

    def test_answer_counts_as_mention(self):
        self.assertEqual(self.read("Mary left"), [])
        self.assertEqual(self.answer("yes", BILL), "Yes, Bill")
        self.assertEqual(self.read("he left"), ["Bill"])

    def test_answer_is_more_recent_than_question(self):
        self.read("John left")
        self.answer("yes", BILL)
        self.assertEqual(self.read("he left"), ["Bill"])

    def test_answer_makes_older_mentions_fade(self):
        self.read("John left")
        for _ in range(4):
            self.answer("yes", MARY)
        self.assertEqual(self.read("he left"), [None])

    def test_sentence_without_mentions_does_not_count(self):
        self.read("John left")
        for _ in range(10):
            self.assertEqual(self.answer("ok"), "OK")
        self.assertEqual(self.read("he left"), ["John"])

    # clause

    def test_participants_exclude_each_other(self):
        self.assertEqual(self.read("John saw him"), [None])
        self.assertEqual(self.read("Mike left", "John introduced Bill to him"), ["Mike"])

    def test_order_of_participants_does_not_matter(self):
        # example 20 of Grosz, Joshi and Weinstein (1995)
        sentences = ["John was lost", "he was lost", "he called Mike", "Mike saw him", "he called John"]
        self.assertEqual(self.read(*sentences), ["Mike"])

    def test_passive_clause(self):
        self.assertEqual(self.read("Bill left", "John was seen by him"), ["Bill"])

    def test_nested_clause(self):
        self.assertEqual(self.read("John said that he was lost"), ["John"])
        self.setUp()
        self.assertEqual(self.read("Bill left", "John said that Mary left to him"), ["Bill"])

    def test_part_of_a_participant(self):
        self.assertEqual(self.read("John saw his car"), ["John"])

    def test_implied_subject(self):
        self.assertEqual(self.read("John asked Bill to help him"), ["John"])
        self.setUp()
        self.assertEqual(self.read("John promised Bill to help him"), ["Bill"])
        self.setUp()
        self.assertEqual(self.read("John expected him to win"), [None])

    # reflexive pronouns

    def test_reflexive(self):
        self.assertEqual(self.read("John saw himself"), ["John"])
        self.setUp()
        self.assertEqual(self.read("John left", "he saw himself"), ["John", "John"])

    def test_reflexive_must_be_a_participant(self):
        self.assertEqual(self.read("John left", "Mary saw himself"), [None])

    def test_reflexive_in_nested_clause(self):
        self.assertEqual(self.read("John said that Bill saw himself"), ["Bill"])

    def test_reflexive_implied_subject(self):
        self.assertEqual(self.read("John asked Bill to help himself"), ["Bill"])
        self.setUp()
        self.assertEqual(self.read("John promised Bill to help himself"), ["John"])
        self.setUp()
        self.assertEqual(self.read("John expected himself to win"), ["John"])

    def test_reflexive_part_of_a_participant(self):
        self.assertEqual(self.read("Bill left", "John saw a picture of himself"), ["John"])

    def test_reflexive_most_salient_participant(self):
        self.assertEqual(self.read("John introduced Bill to himself"), ["John"])

    # choice

    def test_ambiguous_pronoun_is_not_resolved(self):
        # both are the subject of a clause in the first sentence
        self.assertEqual(self.read("John said that Bill left", "Mary left", "he left"), [None])

    # all rules together

    def test_example(self):
        sentences = ["John was lost", "he pulled over to Bill", "he asked him where he was"]
        self.assertEqual(self.read(*sentences), ["John", "Bill", "John"])


class TestWritePronouns(unittest.TestCase):

    def setUp(self):
        self.model = Model([PersonModule(), PronounModule()])
        self.dialog_context = self.model.get_dialog_context()
        self.dialog_context.start_sentence()

        self.generator = BasicGenerator(self.model)
        self.generator.add_grammar_rules(
            [
                {
                    "syn": "s() -> sub:subject(E1) 'left'",
                    "if": [Atom("last_output", "left", E1)],
                },
                {
                    "syn": "s() -> sub:name(E1) 'saw' obj:object(E2)",
                    "if": [Atom("last_output", "saw", E1, E2)],
                },
                {
                    "syn": "s() -> sub:name(E1) 'took' obj:name(E2) 'to' obj:car(E3)",
                    "if": [Atom("last_output", "took", E1, E2, E3)],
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
                {"syn": "subject(E1) -> 'he'", "if": [Atom("check_pronoun", E1, E2, [Atom("male", E2)])]},
                {"syn": "subject(E1) -> name(E1)"},
                {
                    "syn": "s() -> sub:name(E1) 'introduced' obj:object(E2) 'to' iobj:object(E3)",
                    "if": [Atom("last_output", "introduced", E1, E2, E3)],
                },
                {
                    "syn": "s() -> sub:name(E1) 'saw' obj:picture(E3, E2)",
                    "if": [Atom("last_output", "saw_picture", E1, E2, E3)],
                },
                {"syn": "picture(E1, E2) -> 'a' 'picture' 'of' object(E2)"},
                {
                    "syn": "object(E1) -> 'himself'",
                    "if": [Atom("check_reflexive_pronoun", E1, E2, [Atom("male", E2)])],
                },
                {"syn": "object(E1) -> 'him'", "if": [Atom("check_pronoun", E1, E2, [Atom("male", E2)])]},
                {"syn": "object(E1) -> name(E1)"},
                # the argument is the owner of the car
                {"syn": "car(E1) -> owner(E1) 'car'"},
                {"syn": "owner(E1) -> 'his'", "if": [Atom("check_pronoun", E1, E2, [Atom("male", E2)])]},
                {"syn": "owner(E1) -> name(E1)"},
                {"syn": "name(E1) -> format(E1)", "format": lambda id: id.id},
            ]
        )

    def write(self, *output) -> str:
        Solver(self.model).solve([Atom("out", *output)])
        return self.generator.generate_output()

    def test_unknown_entity(self):
        self.assertEqual(self.write("left", JOHN), "John left")

    def test_features_must_match(self):
        self.dialog_context.add_mention(MARY, "sub")
        self.assertEqual(self.write("left", MARY), "Mary left")

    def test_most_salient_entity(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "obj")
        self.assertEqual(self.write("left", JOHN), "he left")
        self.assertEqual(self.write("left", BILL), "Bill left")

    def test_ambiguous_pronoun_is_not_used(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "sub")
        self.assertEqual(self.write("left", JOHN), "John left")

    def test_other_participants_are_excluded(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "obj")
        self.assertEqual(self.write("saw", JOHN, BILL), "John saw him")

    def test_most_salient_object(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "obj")
        self.assertEqual(self.write("saw", MARY, BILL), "Mary saw Bill")
        self.setUp()
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "obj")
        self.assertEqual(self.write("saw", MARY, JOHN), "Mary saw him")

    def test_same_participant_twice(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.assertEqual(self.write("saw", JOHN, JOHN), "John saw himself")
        # features are not known to match
        self.assertEqual(self.write("saw", MARY, MARY), "Mary saw Mary")

    def test_reflexive_without_earlier_mention(self):
        self.assertEqual(self.write("saw", JOHN, JOHN), "John saw himself")

    def test_reflexive_part_of_a_participant(self):
        picture = Id("p1", "picture")
        self.assertEqual(self.write("saw_picture", JOHN, JOHN, picture), "John saw a picture of himself")
        self.setUp()
        self.assertEqual(self.write("saw_picture", MARY, JOHN, picture), "Mary saw a picture of John")

    def test_reflexive_most_salient_participant(self):
        self.assertEqual(self.write("introduced", JOHN, BILL, JOHN), "John introduced Bill to himself")
        self.assertEqual(self.write("introduced", JOHN, BILL, BILL), "John introduced Bill to Bill")

    def test_output_counts_afterwards(self):
        self.assertEqual(self.write("saw", JOHN, BILL), "John saw Bill")
        self.assertEqual(self.write("left", JOHN), "he left")

    def test_nested_clause(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "obj")
        self.assertEqual(self.write("told", JOHN, MARY, BILL), "John told that Mary left to him")

    def test_implied_subject(self):
        self.dialog_context.add_mention(JOHN, "sub")
        self.dialog_context.add_mention(BILL, "obj")
        self.assertEqual(self.write("asked", JOHN, BILL), "John asked him to tell him")

    def test_mention_in_output_sentence(self):
        self.assertEqual(self.write("asked", JOHN, BILL), "John asked Bill to tell him")
