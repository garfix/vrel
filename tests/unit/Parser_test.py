import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.constants import E1
from vrel.entity.Grammar import Grammar
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.grammar.en_us_write import get_en_us_write_grammar
from vrel.processor.parser.BasicParser import BasicParser
from vrel.dsl.SimpleGrammarRulesParser import SimpleGrammarRulesParser


class TestParser(unittest.TestCase):

    def test_rules_parser(self):

        tests = [
            {
                "rule": {"syn": "s(V) -> np(E1) vp(V, E1)"},
                "variants": [
                    "s(V) -> np(E1) ' ' vp(V, E1)",
                ],
            },
            {
                "rule": {"syn": "s(V) -> np(E1) + vp(V, E1)"},
                "variants": [
                    "s(V) -> np(E1) vp(V, E1)",
                ],
            },
            {
                "rule": {"syn": "s(V) -> np(E1) ~ vp(V, E1)"},
                "variants": [
                    "s(V) -> np(E1) ' ' vp(V, E1)",
                    "s(V) -> np(E1) vp(V, E1)",
                ],
            },
            {
                "rule": {"syn": "s(V) -> np(E1) 'too'? vp(V, E1)"},
                "variants": [
                    "s(V) -> np(E1) ' ' 'too' ' ' vp(V, E1)",
                    "s(V) -> np(E1) ' ' vp(V, E1)",
                ],
            },
            {
                "rule": {"syn": "s(V) -> np(E1)+'too'? vp(V, E1)"},
                "variants": [
                    "s(V) -> np(E1) 'too' ' ' vp(V, E1)",
                    "s(V) -> np(E1) ' ' vp(V, E1)",
                ],
            },
            {
                "rule": {"syn": "s(V) -> 'too'? np(E1) vp(V, E1)"},
                "variants": [
                    "s(V) -> 'too' ' ' np(E1) ' ' vp(V, E1)",
                    "s(V) -> np(E1) ' ' vp(V, E1)",
                ],
            },
        ]

        for test in tests:
            grammar = Grammar([])
            SimpleGrammarRulesParser().parse_read_grammar([test["rule"]], grammar)
            rules = [str(rule) for rule in grammar.index["s"][1]]
            self.assertEqual(rules, test["variants"])

    def test_parser_process(self):

        simple_grammar = [
            {"syn": "s(V) -> np(E1) vp(V, E1)"},
            {"syn": "vp(V, E1) -> verb(V) np(E1)"},
            {"syn": "np(E1) -> noun(E1)"},
            {"syn": "noun(E1) -> proper_noun(E1)"},
            {"syn": "proper_noun(E1) -> 'john'"},
            {"syn": "proper_noun(E1) -> 'mary'"},
            {"syn": "verb(V) -> 'loves'"},
        ]

        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)

        system = BasicSystem(model=Model([]), parser=parser)

        request = SentenceRequest("John loves Mary")
        response = system.enter(request)
        self.assertEqual(
            response.products[0].parse_trees[0].inline_str(),
            "s(np(noun(proper_noun(john 'john'))) vp(verb(loves 'loves') np(noun(proper_noun(mary 'mary')))))",
        )

    def test_several_sentences(self):
        """
        Each `s` is a sentence. Sentences can have a different number of arguments
        """
        parser = BasicParser()
        parser.add_grammar_rules(
            [
                {"syn": "s(E1) -> name(E1) 'sleeps'+'.'"},
                {"syn": "s(E1, E2) -> name(E1) 'sees' name(E2)+'.'"},
                {"syn": "s() -> 'who' 'sleeps'+'?'"},
                # a sentence inside a sentence is not a sentence of the text
                {"syn": "s(E1) -> 'then' s(E1)"},
                {"syn": "name(E1) -> 'john'"},
                {"syn": "name(E1) -> 'mary'"},
            ]
        )
        system = BasicSystem(model=Model([]), parser=parser)

        for text, sentences in [
            ("John sleeps.", ["john sleeps."]),
            ("John sees Mary. Then Mary sleeps.\nWho sleeps?", ["john sees mary.", "then mary sleeps.", "who sleeps?"]),
        ]:
            response = system.enter(SentenceRequest(text))
            self.assertEqual(len(response.products), 1)
            self.assertEqual([self.get_text(tree) for tree in response.products[0].parse_trees], sentences)

    def get_text(self, node) -> str:
        return node.form + "".join(self.get_text(child) for child in node.children)

    def test_fewer_sentences_are_better(self):
        """
        Without punctuation, a text can be a single sentence, or several
        """
        parser = BasicParser()
        parser.add_grammar_rules(
            [
                {"syn": "s() -> 'john' 'sleeps'"},
                {"syn": "s() -> 'mary' 'walks'"},
                {"syn": "s() -> 'john' 'sleeps' 'mary' 'walks'"},
            ]
        )
        system = BasicSystem(model=Model([]), parser=parser)

        response = system.enter(SentenceRequest("John sleeps Mary walks"))
        self.assertEqual([len(product.parse_trees) for product in response.products], [1, 2])

    def test_quote(self):

        simple_grammar = [
            {"syn": "s(V) -> np(E1)+'\\''+'s' np(E2)"},
            {"syn": "np(E1) -> 'john'"},
            {"syn": "np(E1) -> 'shoe'"},
        ]

        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)

        system = BasicSystem(model=Model([]), parser=parser)

        # note: two spaces
        request = SentenceRequest("John's  shoe")
        response = system.enter(request)

        self.assertEqual(
            response.products[0].parse_trees[0].inline_str(), "s(np(john 'john') ' ''' s 's' np(shoe 'shoe'))"
        )

    def test_syntax_error(self):
        simple_grammar = [
            {"syn": "s(V) => proper_noun(E1) verb(V)"},
            {"syn": "proper_noun(E1) -> 'mary'"},
            {"syn": "verb(V) -> 'walks'"},
        ]

        try:
            parser = BasicParser()
            parser.add_grammar_rules(simple_grammar)
        except Exception as e:
            self.assertEqual(str(e), "Missing -> operator in 'syn' value: s(V) => proper_noun(E1) verb(V)")

    def test_parse_error(self):
        simple_read_grammar = [
            {"syn": "s(V) -> proper_noun(E1) verb(V)"},
            {"syn": "proper_noun(E1) -> 'mary'"},
            {"syn": "verb(V) -> 'walks'"},
        ]

        model = Model([])

        parser = BasicParser()
        parser.add_grammar_rules(simple_read_grammar)
        generator = BasicGenerator(model)
        generator.add_grammar_rules(get_en_us_write_grammar())

        system = BasicSystem(model=model, parser=parser, output_generator=generator)

        request = SentenceRequest("Mary talks")
        system.enter(request)
        response = generator.generate_output()
        self.assertEqual(response, "Could not understand: talks ...")
