import unittest

from vrel.dsl.SimpleGrammarRulesParser import SimpleGrammarRulesParser
from vrel.entity.Atom import Atom
from vrel.entity.Grammar import Grammar


class TestSimpleGrammarRulesParser(unittest.TestCase):

    def parse(self, syntax: str):
        SimpleGrammarRulesParser().parse_read_grammar([{"syn": syntax, "sem": lambda: []}], Grammar([]))

    def test_single_subject(self):
        self.parse("s() -> sub:np(E1) 'saw' obj:np(E2)")
        self.parse("infinitive(sub:E1) -> 'to' 'see' obj:np(E2)")

    def test_two_subjects(self):
        for syntax in [
            "s() -> sub:np(E1) 'knew' 'where' sub:np(E2) 'was'",
            "infinitive(sub:E1) -> 'to' 'know' 'where' sub:np(E2) 'was'",
        ]:
            with self.assertRaisesRegex(Exception, "only one subject"):
                self.parse(syntax)

    def test_two_implied_subjects(self):
        with self.assertRaisesRegex(Exception, "used twice"):
            self.parse("infinitive(sub:E1, sub:E2) -> 'to' 'see'")

    def test_condition_is_a_string(self):
        grammar = [{"syn": "s() -> 'OK'", "if": [Atom("last_output", "ok")]}]
        with self.assertRaisesRegex(Exception, "must be a string"):
            SimpleGrammarRulesParser().parse_write_grammar(grammar, Grammar([]))
