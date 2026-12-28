import unittest

from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.constants import E1, E2
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.PronounModule import PronounModule
from vrel.module.SameAsModule import SameAsModule
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor


def thing(name: str) -> Id:
    return Id(name, "thing")


class BlocksModule(PlainReadWriteModule):
    """
    A block world with two red blocks and a blue one, two pyramids, and two boxes
    """

    def __init__(self) -> None:
        super().__init__()

        for predicate in ["block", "pyramid", "box", "red", "blue", "green", "big", "small"]:
            self.add_relation(
                Relation(predicate, parameters=[Parameter("id", "thing")], query_function=self.common_query)
            )
        self.add_relation(
            Relation(
                "in",
                parameters=[Parameter("id", "thing"), Parameter("container", "thing")],
                query_function=self.common_query,
            )
        )

        self.add_thing("big-red-block", ["block", "big", "red"])
        self.add_thing("small-red-block", ["block", "small", "red"])
        self.add_thing("blue-block", ["block", "big", "blue"])
        self.add_thing("green-pyramid", ["pyramid", "small", "green"])
        self.add_thing("blue-pyramid", ["pyramid", "big", "blue"])
        self.add_thing("big-box", ["box", "big"])
        self.add_thing("small-box", ["box", "small"])
        self.add_atom(Atom("in", thing("blue-block"), thing("big-box")))
        self.add_atom(Atom("in", thing("small-red-block"), thing("small-box")))

    def add_thing(self, name: str, predicates: list[str]):
        for predicate in predicates:
            self.add_atom(Atom(predicate, thing(name)))

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.select(context.relation, context.relation.get_parameter_names(), arguments)


class TestDefiniteDescriptions(unittest.TestCase):
    """
    Tests the definite descriptions in docs/techniques/pronouns.md
    """

    def setUp(self):
        self.same_as = SameAsModule()
        model = Model([BlocksModule(), self.same_as, PronounModule()])

        rules = [
            {"syn": "s() -> clause()", "sem": lambda clause: Atom("resolve_anaphora", [clause])},
            {"syn": "clause() -> 'grasp' obj:np(E1)", "sem": lambda np: np},
            {"syn": "clause() -> sub:np(E1) 'supports' obj:np(E2)", "sem": lambda np1, np2: np1.mod(np2)},
            {"syn": "np(E1) -> 'the' nbar(E1)", "sem": lambda nbar: nbar, "ref": Reference(E1)},
            {"syn": "np(E1) -> 'it'", "sem": lambda: Atom("block", E1), "ref": Reference(E1, pronoun=True)},
            {"syn": "nbar(E1) -> noun(E1)", "sem": lambda noun: noun},
            {"syn": "nbar(E1) -> adj(E1) nbar(E1)", "sem": lambda adj, nbar: nbar.mod(adj)},
            {"syn": "nbar(E1) -> nbar(E1) 'in' obl:np(E2)", "sem": lambda nbar, np: nbar.mod(Atom("in", E1, E2).mod(np))},
        ]
        for noun in ["block", "pyramid", "box"]:
            rules.append({"syn": f"noun(E1) -> '{noun}'", "sem": lambda noun=noun: Atom(noun, E1)})
        for adj in ["red", "blue", "green", "big", "small"]:
            rules.append({"syn": f"adj(E1) -> '{adj}'", "sem": lambda adj=adj: Atom(adj, E1)})

        parser = BasicParser()
        parser.add_grammar_rules(rules)
        self.system = BasicSystem(model=model, parser=parser, composer=SemanticComposer(), executor=AtomExecutor())

    def read(self, *sentences: str) -> list[str | None]:
        """
        Returns the names of the referents in the last sentence
        """
        for sentence in sentences:
            request = SentenceRequest(sentence)
            self.system.enter(request)

        return self.find_referents(request.semantic_sentence.dialog_parse_tree)

    def find_referents(self, node: ParseTreeNode) -> list[str | None]:
        referents = []
        if node.rule.ref:
            names = [id.id for id in self.same_as.get_same_as(Id(node.rule.ref.id.name, "entity")) if id.type == "thing"]
            referents.append(names[0] if names else None)
        for child in node.children:
            referents.extend(self.find_referents(child))
        return referents

    def test_only_one_in_the_world(self):
        self.assertEqual(self.read("grasp the big red block"), ["big-red-block"])

    def test_ambiguous(self):
        self.assertEqual(self.read("grasp the pyramid"), [None])

    def test_unknown(self):
        self.assertEqual(self.read("grasp the green block"), [None])

    def test_most_salient(self):
        self.assertEqual(self.read("grasp the blue pyramid", "grasp the pyramid"), ["blue-pyramid"])
        self.assertEqual(self.read("grasp the green pyramid", "grasp the pyramid"), ["green-pyramid"])

    def test_pronoun_needs_a_mention(self):
        self.assertEqual(self.read("grasp it"), [None])
        self.assertEqual(self.read("grasp the blue block", "grasp it"), ["blue-block"])

    def test_description_reaches_further_than_pronoun(self):
        others = ["grasp the big box", "grasp the big box", "grasp the big box", "grasp the big box"]
        self.assertEqual(self.read("grasp the blue block", *others, "grasp it"), [None])
        self.assertEqual(self.read("grasp the blue block"), ["blue-block"])

    def test_other_participant_is_excluded(self):
        self.assertEqual(self.read("the blue pyramid supports the pyramid"), ["blue-pyramid", "green-pyramid"])

    def test_modifier_is_part_of_the_description(self):
        self.assertEqual(self.read("grasp the block in the big box"), ["blue-block", "big-box"])

    def test_inner_description_is_resolved_first(self):
        self.assertEqual(self.read("grasp the small box", "grasp the block in the box"), ["small-red-block", "small-box"])
        self.assertEqual(self.read("grasp the big box", "grasp the block in the box"), ["blue-block", "big-box"])


if __name__ == "__main__":
    unittest.main()
