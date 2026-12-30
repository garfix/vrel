import pathlib

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
from vrel.dsl.load_rules import load_induction_rules, load_rules, load_write_rules
from vrel.grammar.en_us_write import get_en_us_write_grammar
from vrel.module.DeductionModule import DeductionModule
from vrel.module.InductionModule import InductionModule
from vrel.module.PronounModule import PronounModule
from vrel.module.SameAsModule import SameAsModule
from vrel.processor.parser.BasicParser import BasicParser
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor
from .PAMModule import PAMModule
from .read_grammar import get_read_grammar
from .write_grammar import get_write_grammar

# The static part: what the system knows about language and the world. It is loaded once, and shared by all systems.

path = pathlib.Path(__file__).parent

parser = BasicParser(sentence_categories=["decl", "question", "command"])
parser.add_grammar_rules(get_read_grammar())

write_rules = load_write_rules(get_en_us_write_grammar()) + load_write_rules(get_write_grammar())
deduction_rules = load_rules(path / "intents.pl") + load_rules(path / "deductions.pl")
plan_analyzer_rules = load_induction_rules(path / "plan_analysis.pl")


def create_system():
    """
    Creates the changing part: what the system remembers of a single dialog
    """

    # define the database

    facts = PAMModule()

    # create a store for same_as relations

    same_as = SameAsModule()

    # pronoun handling

    pronouns = PronounModule()

    # define the intents and other inferences

    inferences = DeductionModule(deduction_rules)

    # add the plan analyzer

    event_memory = PAMModule()
    induction_model = Model([event_memory, inferences, same_as])

    inductions = InductionModule(induction_model, event_memory, plan_analyzer_rules)

    # define the model

    model = Model([facts, inferences, inductions, same_as, pronouns])

    # define the system

    composer = SemanticComposer()
    executor = AtomExecutor()

    generator = BasicGenerator(model, write_rules)

    system = BasicSystem(
        model=model,
        parser=parser,
        composer=composer,
        executor=executor,
        output_generator=generator,
    )

    return system
