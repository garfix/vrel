import unittest

from vrel.core.constants import POS_TYPE_RELATION, POS_TYPE_WORD_FORM
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.Grammar import Grammar
from vrel.entity.RuleConstituent import RuleConstituent
from vrel.processor.parser.earley.EarleyParser import EarleyParser


class TestEarleyParser(unittest.TestCase):

    def test_ambiguity(self):
        # create a toy grammar to generates superfluous sentences (to test the parsing of ambiguity)
        grammarRules = Grammar(
            [
                # s(P1) -> np(E1) vp(P1, E2)
                GrammarRule(
                    RuleConstituent("s", ["P1"], POS_TYPE_RELATION),
                    [
                        RuleConstituent("np", ["E1"], POS_TYPE_RELATION),
                        RuleConstituent(" ", [], POS_TYPE_WORD_FORM),
                        RuleConstituent("vp", ["P1", "E2"], POS_TYPE_RELATION),
                    ],
                ),
                # vp(P1, E1) -> verb(P1) np(E1)
                GrammarRule(
                    RuleConstituent("vp", ["P1", "E1"], POS_TYPE_RELATION),
                    [
                        RuleConstituent("verb", ["P1"], POS_TYPE_RELATION),
                        RuleConstituent(" ", [], POS_TYPE_WORD_FORM),
                        RuleConstituent("np", ["E1"], POS_TYPE_RELATION),
                    ],
                ),
                # superfluous: s(P1) -> np(E1) verb(P1) np(E2)
                GrammarRule(
                    RuleConstituent("s", ["P1"], POS_TYPE_RELATION),
                    [
                        RuleConstituent("np", ["E1"], POS_TYPE_RELATION),
                        RuleConstituent(" ", [], POS_TYPE_WORD_FORM),
                        RuleConstituent("verb", ["P1"], POS_TYPE_RELATION),
                        RuleConstituent(" ", [], POS_TYPE_WORD_FORM),
                        RuleConstituent("np", ["E2"], POS_TYPE_RELATION),
                    ],
                ),
                # np(E1) -> noun(E1)
                GrammarRule(
                    RuleConstituent("np", ["E1"], POS_TYPE_RELATION),
                    [RuleConstituent("noun", ["E1"], POS_TYPE_RELATION)],
                ),
                # noun(E1) -> proper_noun(E1)
                GrammarRule(
                    RuleConstituent("noun", ["E1"], POS_TYPE_RELATION),
                    [RuleConstituent("proper_noun", ["E1"], POS_TYPE_RELATION)],
                ),
                # verb(P1) -> "loves"
                GrammarRule(
                    RuleConstituent("verb", ["P1"], POS_TYPE_RELATION),
                    [RuleConstituent("loves", [], POS_TYPE_WORD_FORM)],
                ),
                # proper_noun(P1) -> "John"
                GrammarRule(
                    RuleConstituent("proper_noun", ["E1"], POS_TYPE_RELATION),
                    [RuleConstituent("john", [], POS_TYPE_WORD_FORM)],
                ),
                # proper_noun(P1) -> "Mary"
                GrammarRule(
                    RuleConstituent("proper_noun", ["E1"], POS_TYPE_RELATION),
                    [RuleConstituent("mary", [], POS_TYPE_WORD_FORM)],
                ),
                # superfluous: noun(P1) -> "John"
                GrammarRule(
                    RuleConstituent("noun", ["E1"], POS_TYPE_RELATION),
                    [RuleConstituent("john", [], POS_TYPE_WORD_FORM)],
                ),
            ]
        )
        parser = EarleyParser()
        result = parser.parse(grammarRules, "John loves Mary")

        self.assertEqual(len(result.products), 4)
        self.assertEqual(
            result.products[0].inline_str(),
            "text(s(np(noun(john 'john')) verb(loves 'loves') np(noun(proper_noun(mary 'mary')))))",
        )
        self.assertEqual(
            result.products[1].inline_str(),
            "text(s(np(noun(proper_noun(john 'john'))) verb(loves 'loves') np(noun(proper_noun(mary 'mary')))))",
        )
        self.assertEqual(
            result.products[2].inline_str(),
            "text(s(np(noun(john 'john')) vp(verb(loves 'loves') np(noun(proper_noun(mary 'mary'))))))",
        )
        self.assertEqual(
            result.products[3].inline_str(),
            "text(s(np(noun(proper_noun(john 'john'))) vp(verb(loves 'loves') np(noun(proper_noun(mary 'mary'))))))",
        )

    def test_grammar_does_not_change(self):
        """
        A grammar can be shared, so parsing a sentence must not add rules to it
        """
        grammar = Grammar(
            [
                GrammarRule(
                    RuleConstituent("s", ["P1"], POS_TYPE_RELATION),
                    [RuleConstituent("yes", [], POS_TYPE_WORD_FORM)],
                )
            ]
        )

        result = EarleyParser().parse(grammar, "yes")

        self.assertEqual(len(result.products), 1)
        self.assertEqual(list(grammar.index.keys()), ["s"])

    def test_text_is_built_in(self):
        """
        A text consists of sentences; a grammar can't change that
        """
        grammar = Grammar(
            [
                GrammarRule(
                    RuleConstituent("text", [], POS_TYPE_RELATION),
                    [RuleConstituent("yes", [], POS_TYPE_WORD_FORM)],
                )
            ]
        )

        with self.assertRaisesRegex(Exception, "'text' is built in"):
            EarleyParser().parse(grammar, "yes")

    def test_look_ahead(self):
        """
        Words that are not in the text don't end up in the chart, and the word "s" doesn't predict the category s
        """
        grammar = Grammar(
            [
                # s() -> noun()+'s'
                GrammarRule(
                    RuleConstituent("s", [], POS_TYPE_RELATION),
                    [
                        RuleConstituent("noun", [], POS_TYPE_RELATION),
                        RuleConstituent("s", [], POS_TYPE_WORD_FORM),
                    ],
                ),
                GrammarRule(
                    RuleConstituent("noun", [], POS_TYPE_RELATION), [RuleConstituent("cat", [], POS_TYPE_WORD_FORM)]
                ),
                GrammarRule(
                    RuleConstituent("noun", [], POS_TYPE_RELATION), [RuleConstituent("dog", [], POS_TYPE_WORD_FORM)]
                ),
            ]
        )

        parser = EarleyParser()
        self.assertEqual(len(parser.parse(grammar, "Cats").products), 1)

        chart = parser.buildChart(grammar, "Cats")
        rules = [str(state.rule) for states in chart.states for state in states]
        self.assertTrue(any("'cat'" in rule for rule in rules))
        self.assertFalse(any("'dog'" in rule for rule in rules))

        # at the position of the "s" there is only the noun, and the sentence that needs the "s"
        self.assertEqual([state.rule.antecedent.predicate for state in chart.states[3]], ["cat", "noun", "s"])
