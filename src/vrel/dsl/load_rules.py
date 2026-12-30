from vrel.dsl.SimpleGrammarRulesParser import SimpleGrammarRulesParser
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.InductionRule import InductionRule
from vrel.entity.InferenceRule import InferenceRule
from vrel.entity.SimpleGrammar import SimpleGrammar

# Rules don't change when they are used, so they can be loaded once, and be shared by several systems


def load_rules(path: str) -> list[InferenceRule]:
    with open(path) as rule_file:
        return SimpleInferenceRuleParser(path).parse_rules(rule_file.read())


def load_induction_rules(path: str) -> list[InductionRule]:
    with open(path) as rule_file:
        return SimpleInferenceRuleParser(path).parse_induction_rules(rule_file.read())


def load_write_rules(simple_grammar: SimpleGrammar) -> list[GrammarRule]:
    parser = SimpleGrammarRulesParser()
    return [parser.parse_simple_rule(simple_rule, True) for simple_rule in simple_grammar]
