import pathlib
import unittest

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.DialogTester import DialogTester
from vrel.core.Model import Model
from vrel.grammar.en_us_write import get_en_us_write_grammar
from vrel.module.DeductionModule import DeductionModule
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor
from .KitchenModule import KitchenModule
from .read_grammar import get_read_grammar
from .write_grammar import get_write_grammar

RECIPE = (
    "put the bowl on the counter, mix the dough with the spoon, put the knife on the counter, "
    + "cut the dough with the knife, put the bowl in the sink"
)

# The questions about cookies are like the ones in Scragg (1975), "Answering Process Questions"
tests = [
    ["How do you make cookies?", RECIPE],
    ["What utensils are on the counter?", "fork"],
    ["What utensils would I get dirty if I made cookies?", "spoon, knife"],
    # the bowl was on the counter for a while
    ["What utensils would be left on the counter after I made cookies?", "knife, fork"],
    # it was only imagined
    ["What utensils are on the counter?", "fork"],
    ["What utensils are dirty?", "None that I know of"],
    # the same rules are used to do it
    ["Make cookies.", "OK"],
    ["What utensils are on the counter?", "knife, fork"],
    ["What utensils are dirty?", "spoon, knife"],
    # without a recipe
    ["What utensils would be left on the counter after I made soup?", "None that I know of"],
]


class KitchenTest(unittest.TestCase):

    def test_kitchen(self):

        path = pathlib.Path(__file__).parent

        facts = KitchenModule()

        inferences = DeductionModule()
        inferences.import_rules(path / "actions.pl")
        inferences.import_rules(path / "intents.pl")

        model = Model([facts, inferences])

        parser = BasicParser()
        parser.add_grammar_rules(get_read_grammar())

        generator = BasicGenerator(model)
        generator.add_grammar_rules(get_en_us_write_grammar())
        generator.add_grammar_rules(get_write_grammar())

        system = BasicSystem(
            model=model,
            parser=parser,
            composer=SemanticComposer(),
            executor=AtomExecutor(),
            output_generator=generator,
        )

        DialogTester(self, tests, system).run()
