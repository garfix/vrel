import unittest

from vrel.core.constants import E1, E2, POS_TYPE_RELATION, POS_TYPE_WORD_FORM
from vrel.entity.Atom import Atom
from vrel.entity.DialogEntity import DialogEntity
from vrel.entity.Grammar import Grammar
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.Id import Id
from vrel.entity.Mention import Mention
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.RuleConstituent import RuleConstituent
from vrel.processor.parser.earley.entity.ChartState import ChartState


class TestCopy(unittest.TestCase):
    """
    A copy with a change is made by a `with_` function, that is based on the `copy` function of the class
    """

    def create_objects(self) -> list:
        np = RuleConstituent("np", ["E1"], POS_TYPE_RELATION, True, True, "sub", {"obj": "E2"})
        noun = RuleConstituent("noun", ["E1"], POS_TYPE_RELATION)
        call = lambda: None
        rule = GrammarRule(np, [noun], call, [Atom("a")], Reference(E1), call, call, call, E1, call, 1)
        atom = Atom("see", E1, E2).mod(Atom("man", E1)).with_determiner(Atom("all")).with_execute([Atom("store")])
        return [
            np,
            rule,
            atom,
            Reference(E1, pronoun=True, reflexive=True),
            ParseTreeNode("np", [ParseTreeNode("noun", [], "man", rule, 1)], "form", rule, 2, [atom]),
            DialogEntity([Id("1", "person")], [Mention(1, "sub")]),
            ChartState(rule, 1, 2, 3),
        ]

    def test_copy_has_all_fields(self):
        # each field has a value that is not the default, so a field that is forgotten shows up here
        for original in self.create_objects():
            with self.subTest(type(original).__name__):
                copy = original.copy()
                self.assertIsNot(copy, original)
                self.assertEqual(vars(copy), vars(original))

    def test_with_changes_only_the_copy(self):
        atom = Atom("see", E1).mod(Atom("man", E1)).with_determiner(Atom("all"))
        changed = atom.with_arguments([E2]).with_modifiers([]).with_determiner(None)

        self.assertEqual(changed, Atom("see", E2))
        self.assertEqual(atom, Atom("see", E1).mod(Atom("man", E1)).with_determiner(Atom("all")))

    def test_copied_entity_has_its_own_mentions(self):
        entity = DialogEntity([Id("1", "person")], [])
        entity.copy().add_mention(Mention(1, "sub"))

        self.assertEqual(entity.mentions, [])

    def test_hash_follows_the_change(self):
        s = RuleConstituent("s", ["E1"], POS_TYPE_RELATION)
        np = RuleConstituent("np", ["E1"], POS_TYPE_RELATION)
        word = RuleConstituent("yes", [], POS_TYPE_WORD_FORM)

        self.assertEqual(np.with_arguments(["E2"]).hash, RuleConstituent("np", ["E2"], POS_TYPE_RELATION).hash)
        self.assertEqual(
            np.with_implied_syntactic_functions({"sub": "E1"}).hash,
            RuleConstituent("np", ["E1"], POS_TYPE_RELATION, implied_syntactic_functions={"sub": "E1"}).hash,
        )
        self.assertEqual(GrammarRule(s, [np]).with_consequents([word]).hash, GrammarRule(s, [word]).hash)
        self.assertEqual(GrammarRule(s, [np]).with_antecedent(np).hash, GrammarRule(np, [np]).hash)

    def test_grammar_with_rules(self):
        s = RuleConstituent("s", [], POS_TYPE_RELATION)
        yes = GrammarRule(s, [RuleConstituent("yes", [], POS_TYPE_WORD_FORM)])
        no = GrammarRule(s, [RuleConstituent("no", [], POS_TYPE_WORD_FORM)])
        grammar = Grammar([yes])

        self.assertEqual(len(grammar.with_rules([no]).find_rules("s", 0)), 2)
        self.assertEqual(len(grammar.find_rules("s", 0)), 1)
