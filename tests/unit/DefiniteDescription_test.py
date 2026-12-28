import pathlib
import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, E3, UNIFICATION
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.entity.Variable import Variable
from vrel.module.DeductionModule import DeductionModule
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.PronounModule import PronounModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.transform.query import make_query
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

        for predicate in ["block", "pyramid", "box", "red", "blue", "green", "big", "small", "thing"]:
            self.add_relation(
                Relation(predicate, parameters=[Parameter("id", "thing")], query_function=self.common_query)
            )
        for predicate in ["in", "support"]:
            self.add_relation(
                Relation(
                    predicate,
                    parameters=[Parameter("id1", "thing"), Parameter("id2", "thing")],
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
        self.add_atom(Atom("support", thing("big-box"), thing("blue-block")))
        self.add_atom(Atom("support", thing("small-box"), thing("small-red-block")))
        self.add_atom(Atom("support", thing("big-red-block"), thing("green-pyramid")))

    def add_thing(self, name: str, predicates: list[str]):
        for predicate in predicates + ["thing"]:
            self.add_atom(Atom(predicate, thing(name)))

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.select(context.relation, context.relation.get_parameter_names(), arguments)


class TestDefiniteDescriptions(unittest.TestCase):
    """
    Tests the definite descriptions in docs/techniques/pronouns.md
    """

    def setUp(self):
        self.same_as = SameAsModule()
        inferences = DeductionModule()
        inferences.import_rules(str(pathlib.Path(__file__).parent.resolve() / "definite_description" / "intents.pl"))
        model = Model([BlocksModule(), inferences, self.same_as, PronounModule()])

        rules = [
            {"syn": "s() -> clause()", "sem": lambda clause: Atom("resolve_anaphora", [clause], Variable("Resolved"), Variable("Unresolved"))},
            {
                "syn": "s() -> 'please' 'grasp' obj:np(E1)",
                "sem": lambda np: Atom("intent_grasp", [np]),
            },
            {
                "syn": "s() -> 'please' 'grasp' obj:np(E1) 'and' command(E2)",
                "sem": lambda np, command: Atom("intent_grasp", [np, command]),
            },
            {"syn": "clause() -> command(E1)", "sem": lambda command: command},
            {"syn": "clause() -> command(E1) 'and' command(E1)", "sem": lambda c1, c2: c1.mod(c2)},
            # the implied subject is "you"
            {"syn": "command(sub:E1) -> 'grasp' obj:np(E2)", "sem": lambda np: np},
            {
                "syn": "command(sub:E1) -> 'find' obj:np(E2) 'in' obl:np(E3)",
                "sem": lambda np1, np2: np1.mod(np2).mod(Atom("in", E2, E3)),
            },
            {"syn": "clause() -> sub:np(E1) 'supports' obj:np(E2)", "sem": lambda np1, np2: np1.mod(np2)},
            {"syn": "np(E1) -> 'the' nbar(E1)", "sem": lambda nbar: nbar, "ref": Reference(E1)},
            {"syn": "np(E1) -> 'a' nbar(E1)", "sem": lambda nbar: nbar},
            {"syn": "np(E1) -> 'it'", "sem": lambda: Atom("thing", E1), "ref": Reference(E1, pronoun=True)},
            {"syn": "nbar(E1) -> noun(E1)", "sem": lambda noun: noun},
            {"syn": "nbar(E1) -> adj(E1) nbar(E1)", "sem": lambda adj, nbar: nbar.mod(adj)},
            {"syn": "nbar(E1) -> nbar(E1) 'in' obl:np(E2)", "sem": lambda nbar, np: nbar.mod(Atom("in", E1, E2).mod(np))},
        ]
        rules.extend(
            [
                {"syn": "nbar(E1) -> nbar(E1) relative_clause(E1)", "sem": lambda nbar, relative: nbar.mod(relative)},
                {
                    "syn": "relative_clause(sub:E1) -> 'that' 'supports' obj:np(E2)",
                    "sem": lambda np: Atom("support", E1, E2).mod(np),
                },
            ]
        )
        for noun in ["block", "pyramid", "box", "thing"]:
            rules.append({"syn": f"noun(E1) -> '{noun}'", "sem": lambda noun=noun: Atom(noun, E1)})
        for adj in ["red", "blue", "green", "big", "small"]:
            rules.append({"syn": f"adj(E1) -> '{adj}'", "sem": lambda adj=adj: Atom(adj, E1)})

        parser = BasicParser()
        parser.add_grammar_rules(rules)
        Unresolved = Variable("Unresolved")
        Phrase = Variable("Phrase")
        Candidates = Variable("Candidates")
        first_unresolved = [
            Atom("last_output", "unresolved", Unresolved),
            Atom(UNIFICATION, Unresolved, [Atom("unresolved", Phrase, Candidates)]),
        ]

        generator = BasicGenerator(model)
        generator.add_grammar_rules(
            [
                {"syn": "s() -> 'OK'", "if": [Atom("last_output", "grasped")]},
                {"syn": "s() -> 'There is no such thing'", "if": [Atom("last_output", "no_such_thing")]},
                {
                    "syn": "s() -> 'I don\\'t understand which one you mean:' format(Candidates)",
                    "if": first_unresolved + [Atom("not_empty", Candidates)],
                    "format": lambda candidates: " or ".join("the " + id.id for id in candidates),
                },
                {
                    "syn": "s() -> 'I don\\'t know what you mean by' format(Phrase)",
                    "if": first_unresolved,
                    "format": lambda phrase: f'"{phrase}"',
                },
            ]
        )

        self.model = model
        self.system = BasicSystem(model=model, parser=parser, composer=SemanticComposer(), executor=AtomExecutor(), output_generator=generator)

    def read(self, *sentences: str) -> list[str | None]:
        """
        Returns the names of the referents in the last sentence
        """
        for sentence in sentences:
            request = SentenceRequest(sentence)
            self.system.enter(request)

        return self.find_referents(request.semantic_sentence.dialog_parse_tree)

    def find(self, *sentences: str) -> list[dict]:
        """
        Returns the results of executing the last sentence: the names of the things, in alphabetical order
        """
        for sentence in sentences:
            result = self.system.enter(SentenceRequest(sentence))

        # the variables of the main atom
        resolved, unresolved = result.products[0].bindings[0].values()
        names = []
        for binding in Solver(self.model).solve(make_query(resolved)):
            names.append(sorted({id.id for id in binding.values()}))
        return names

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
        self.assertEqual(self.read("grasp the blue block", *others, "grasp it"), ["big-box"])
        self.assertEqual(self.read("grasp the blue block"), ["blue-block"])

    def test_other_participant_is_excluded(self):
        self.assertEqual(self.read("the blue pyramid supports the pyramid"), ["blue-pyramid", "green-pyramid"])

    def test_modifier_is_part_of_the_description(self):
        self.assertEqual(self.read("grasp the block in the big box"), ["blue-block", "big-box"])

    def test_inner_description_is_resolved_first(self):
        self.assertEqual(self.read("grasp the small box", "grasp the block in the box"), ["small-red-block", "small-box"])
        self.assertEqual(self.read("grasp the big box", "grasp the block in the box"), ["blue-block", "big-box"])


    # the referent replaces the variable

    def test_referent_is_used_in_execution(self):
        # nothing is left to be found: the pyramid is known
        self.assertEqual(self.find("grasp the blue pyramid", "grasp the pyramid"), [[]])
        self.setUp()
        # ambiguous
        self.assertEqual(self.find("grasp the pyramid"), [["green-pyramid"], ["blue-pyramid"]])

    def test_referent_in_same_sentence(self):
        self.assertEqual(self.find("grasp a blue block and find it in the big box"), [["blue-block"]])
        self.setUp()
        self.assertEqual(self.find("grasp a blue block and find it in the small box"), [])

    def test_two_references_to_same_entity(self):
        self.assertEqual(self.find("grasp a small block and grasp the block that supports it"), [])
        self.setUp()
        self.assertEqual(
            self.find("grasp a pyramid and grasp the block that supports it"), [["big-red-block", "green-pyramid"]]
        )

    def test_description_depends_on_same_sentence(self):
        self.assertEqual(
            self.find("grasp a block and grasp the thing that supports it"),
            [["small-box", "small-red-block"], ["big-box", "blue-block"]],
        )

    def test_dependent_description_is_not_resolved_beforehand(self):
        self.assertEqual(
            self.find("grasp the big box", "grasp a small block and grasp the thing that supports it"),
            [["small-box", "small-red-block"]],
        )

    def test_description_refers_to_same_sentence(self):
        self.assertEqual(self.find("grasp a blue block and find the block in the big box"), [["blue-block"]])


    # unresolved references

    def ask(self, *sentences: str) -> str:
        for sentence in sentences:
            self.system.enter(SentenceRequest(sentence))
            answer = self.system.get_output()
        return answer

    def test_ambiguous_reference(self):
        self.assertEqual(
            self.ask("please grasp the pyramid"),
            "I don't understand which one you mean: the green-pyramid or the blue-pyramid",
        )

    def test_pronoun_without_candidate(self):
        self.assertEqual(self.ask("please grasp it"), "I don't know what you mean by \"it\"")

    def test_description_without_candidate(self):
        self.assertEqual(self.ask("please grasp the green block"), "I don't know what you mean by \"the green block\"")

    def test_resolved_reference(self):
        self.assertEqual(self.ask("please grasp the blue pyramid"), "OK")
        self.assertEqual(self.ask("please grasp the pyramid"), "OK")
        self.assertEqual(self.ask("please grasp a green block"), "There is no such thing")

    def test_only_the_most_salient_are_candidates(self):
        self.assertEqual(
            self.ask("please grasp the blue block", "please grasp the block in the small box"), "OK"
        )
        self.setUp()
        self.read("grasp the blue block and grasp the small red block")
        self.assertEqual(
            self.ask("please grasp the block"),
            "I don't understand which one you mean: the blue-block or the small-red-block",
        )

    def test_dependent_description_is_not_unresolved(self):
        self.assertEqual(self.ask("please grasp a pyramid and grasp the thing that supports it"), "OK")


if __name__ == "__main__":
    unittest.main()
