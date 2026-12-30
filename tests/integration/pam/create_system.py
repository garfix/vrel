import pathlib

from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.Model import Model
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


def create_system():
    path = pathlib.Path(__file__).parent

    # define the database

    facts = PAMModule()

    # create a store for same_as relations

    same_as = SameAsModule()

    # pronoun handling

    pronouns = PronounModule()

    # define the intents and other inferences

    inferences = DeductionModule()
    inferences.import_rules(path / "intents.pl")
    inferences.import_rules(path / "deductions.pl")

    # add the plan analyzer

    event_memory = PAMModule()
    induction_model = Model([event_memory, inferences, same_as])

    inductions = InductionModule(induction_model, event_memory)
    inductions.import_plan_analyzer_rules(path / "plan_analysis.pl")

    # define the model

    model = Model([facts, inferences, inductions, same_as, pronouns])

    # define the system

    parser = BasicParser(sentence_categories=["decl", "question", "command"])
    parser.add_grammar_rules(get_read_grammar())

    composer = SemanticComposer()
    executor = AtomExecutor()

    generator = BasicGenerator(model)
    generator.add_grammar_rules(get_en_us_write_grammar())
    generator.add_grammar_rules(get_write_grammar())

    system = BasicSystem(
        model=model,
        parser=parser,
        composer=composer,
        executor=executor,
        output_generator=generator,
    )

    return system
