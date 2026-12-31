import unittest

from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.core.constants import COMBINED, E1, E2, _
from vrel.entity.Atom import Atom
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor


class TestComposer(unittest.TestCase):

    def test_missing_sem(self):
        simple_grammar = [
            {
                "syn": "s(E1) -> proper_noun(E1) verb(V)",
                "sem": lambda proper_noun, verb: proper_noun + verb,
            },
            {"syn": "proper_noun(E1) -> 'mary'"},
            {"syn": "verb(E1) -> 'walks'"},
        ]

        model = Model([])
        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        composer = SemanticComposer()
        executor = AtomExecutor()

        system = BasicSystem(model=model, parser=parser, composer=composer, executor=executor)

        exception_occurred = False
        try:
            system.enter(SentenceRequest("Mary walks"))
        except Exception as e:
            self.assertEqual(str(e), "Rule 'proper_noun(E1) -> 'mary'' is missing key 'sem'")
            exception_occurred = True

        self.assertEqual(exception_occurred, True)

    def test_variable_unification(self):

        simple_grammar = [
            {
                "syn": "s(E1) -> np(E2) verb(E2, E3) np(E3)",
                "sem": lambda np1, verb, np2: Atom(verb, np1, np2),
            },
            {"syn": "verb(E1, E2) -> 'flows' 'to'", "sem": lambda: "flows"},
            {
                "syn": "np(E1) -> det(E1) nbar(E1)",
                "sem": lambda det, nbar: nbar.mod(det),
            },
            {"syn": "det(E1) -> 'the'", "sem": lambda: Atom("quantifier" "the")},
            {"syn": "nbar(E1) -> noun(E1)", "sem": lambda noun: Atom(noun, E1)},
            {"syn": "noun(E1) -> 'river'", "sem": lambda: "river"},
            {"syn": "noun(E1) -> 'sea'", "sem": lambda: "sea"},
        ]

        model = Model([])
        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        composer = SemanticComposer()

        system = BasicSystem(
            model=model,
            parser=parser,
            composer=composer,
        )

        request = SentenceRequest("The river flows to the sea")
        response = system.enter(request)

        semantics = response.products[0].sentences[0].semantics
        # todo

    def test_special_category(self):

        simple_grammar = [
            {"syn": "s(V) -> np(E1) 'sleeps'", "sem": lambda np: np},
            {
                "syn": "np(E1) -> proper_noun(E1)",
                "sem": lambda proper_noun: proper_noun,
            },
            {"syn": "proper_noun(E1) -> /\\w+/", "sem": lambda token: token},
            {"syn": "proper_noun(E1) -> /\\w+ \\w+/", "sem": lambda token: token},
        ]

        model = Model([])
        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        composer = SemanticComposer()

        system = BasicSystem(model=model, parser=parser)

        # two tokens

        system = BasicSystem(model=model, parser=parser, composer=composer)

        request = SentenceRequest("John Walker sleeps")
        response = system.enter(request)
        self.assertEqual(str(response.products[0].sentences[0].semantics), "John Walker")

    def test_multiple_root_variables(self):

        simple_grammar = [
            {"syn": "s(E1, E2) -> np(E1) vp(E2)", "sem": lambda np, vp: np + vp},
            {"syn": "np(E1) -> 'john'", "sem": lambda: "john"},
            {"syn": "vp(E1) -> 'sleeps'", "sem": lambda: "sleeps"},
        ]

        model = Model([])
        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        composer = SemanticComposer()

        system = BasicSystem(
            model=model,
            parser=parser,
            composer=composer,
        )

        request = SentenceRequest("John sleeps")
        product = system.enter(request)
        self.assertEqual(product.products[0].sentences[0].root_variables, ["$1", "$2"])

    def test_regexp(self):

        simple_grammar = [
            {"syn": "s(V) -> 'does' np(E1) 'sleep'~'?'", "sem": lambda np: np},
            {
                "syn": "np(E1) -> proper_noun(E1)",
                "sem": lambda proper_noun: proper_noun,
            },
            {"syn": "proper_noun(E1) -> /\\w+/", "sem": lambda token: token},
        ]

        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        composer = SemanticComposer()

        system = BasicSystem(
            model=Model([]),
            parser=parser,
            composer=composer,
        )

        # basic

        request = SentenceRequest("Does John sleep?")
        response = system.enter(request)

        # product: BasicParserProduct = request.get_current_product(parser)
        self.assertEqual(str(response.products[0].sentences[0].semantics), "John")

    def test_new_variables_in_attachment(self):
        """
        A variable that only occurs in the semantics is different for each phrase, wherever it is in the atom
        """

        simple_grammar = [
            {"syn": "s(E1) -> np(E1) 'borders' np(E2)", "sem": lambda np1, np2: [np1, np2]},
            {"syn": "np(E1) -> 'a' nbar(E1)", "sem": lambda nbar: nbar},
            {
                "syn": "np(E1) -> 'no' nbar(E1)",
                "sem": lambda nbar: nbar.with_determiner(Atom("det_none", E1, COMBINED)),
            },
            {
                "syn": "nbar(E1) -> 'rich' nbar(E1)",
                "sem": lambda nbar: nbar.mod(Atom("income", E1, E2)).mod(Atom("high", E2)),
            },
            {
                "syn": "nbar(E1) -> 'new' nbar(E1)",
                "sem": lambda nbar: nbar.with_execute([Atom("store", [Atom("since", E1, E2)])]),
            },
            {"syn": "nbar(E1) -> 'country'", "sem": lambda: Atom("country", E1)},
        ]

        def compose(text: str) -> list[Atom]:
            parser = BasicParser()
            parser.add_grammar_rules(simple_grammar)
            system = BasicSystem(model=Model([]), parser=parser, composer=SemanticComposer())
            return system.enter(SentenceRequest(text)).products[0].sentences[0].semantics

        # modifiers: each country has its own income, and this is the one that is high
        country1, country2 = compose("a rich country borders a rich country")
        for country in [country1, country2]:
            income, high = country.get_modifier_atoms()
            self.assertEqual(country.arguments[0], income.arguments[0])
            self.assertEqual(income.arguments[1], high.arguments[0])
        self.assertNotEqual(
            country1.get_modifier_atoms()[1].arguments[0], country2.get_modifier_atoms()[1].arguments[0]
        )

        # determiner: has the variable of the noun
        country1, country2 = compose("no country borders no country")
        self.assertEqual(country1.arguments[0], country1.determiner.arguments[0])
        self.assertEqual(country2.arguments[0], country2.determiner.arguments[0])

        # executed atoms
        country1, country2 = compose("a new country borders a new country")
        since1 = country1.exec[0].arguments[0][0]
        since2 = country2.exec[0].arguments[0][0]
        self.assertEqual(country1.arguments[0], since1.arguments[0])
        self.assertNotEqual(since1.arguments[1], since2.arguments[1])

    def test_anonymous_variable(self):
        simple_grammar = [
            {
                "syn": "s(_) -> np(E1) verb(_, E1) np(_)",
                "sem": lambda np1, verb, np2: [np1, verb, np2, Atom("event", _), Atom("event", _)],
            },
            {"syn": "verb(E1, E2) -> 'saw'", "sem": lambda: Atom("see", E1, E2)},
            {"syn": "np(E1) -> 'mary'", "sem": lambda: Atom("mary", E1)},
            {"syn": "np(E1) -> 'john'", "sem": lambda: Atom("john", E1)},
        ]

        parser = BasicParser()
        parser.add_grammar_rules(simple_grammar)
        system = BasicSystem(model=Model([]), parser=parser, composer=SemanticComposer())
        semantics = system.enter(SentenceRequest("Mary saw John")).products[0].sentences[0].semantics
        mary, see, john, event1, event2 = semantics

        self.assertEqual(see.arguments[1], mary.arguments[0])

        # each `_` is a different variable, both in the syntax and in the semantics
        variables = [atom.arguments[0].name for atom in semantics]
        self.assertEqual(len(set(variables)), 5)
        self.assertNotIn("_", variables)
