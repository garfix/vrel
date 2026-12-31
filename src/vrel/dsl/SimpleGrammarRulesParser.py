import re

from vrel.core.constants import POS_TYPE_REG_EXP, POS_TYPE_RELATION, POS_TYPE_WORD_FORM, SYN_FUNCTION_SUBJECT, TERMINAL
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.Grammar import Grammar
from vrel.entity.RuleConstituent import RuleConstituent
from vrel.entity.SimpleGrammarRule import SimpleGrammarRule
from vrel.entity.SimpleGrammar import SimpleGrammar
from vrel.entity.Variable import ANONYMOUS


class SimpleGrammarRulesParser:
    re_tokens: re.Pattern
    re_identifier: re.Pattern
    re_variable: re.Pattern
    condition_parser: SimpleInferenceRuleParser

    def __init__(self) -> None:
        self.condition_parser = SimpleInferenceRuleParser()
        self.re_tokens = re.compile(
            "("
            + "|".join(
                [
                    "\\?",
                    ",",
                    "->",
                    "\\(",
                    "\\)",
                    "/(?:\\\\/|[^/])+/",
                    "'(?:\\\\'|[^'])+'",
                    '"(?:\\\\"|[^"])+"',
                    "[A-Z]\\w*",
                    "\\w+",
                    "\\+",
                    "~",
                    ":",
                ]
            )
            + ")"
        )
        self.re_identifier = re.compile("^\\w+$")
        self.re_variable = re.compile("^[A-Z]\\w*$")

    def parse_read_grammar(self, simple_grammar: SimpleGrammar, grammar: Grammar) -> Grammar:
        return self.parse_grammar(simple_grammar, grammar, False)

    def parse_write_grammar(self, simple_grammar: SimpleGrammar, grammar: Grammar) -> Grammar:
        return self.parse_grammar(simple_grammar, grammar, True)

    def parse_grammar(self, simple_grammar: SimpleGrammar, grammar: Grammar, write_rules: bool) -> Grammar:
        for simple_rule in simple_grammar:
            rule = self.parse_simple_rule(simple_rule, write_rules)
            grammar.add_rule(rule)

    def parse_simple_rule(self, simple_rule: SimpleGrammarRule, write_rules: bool) -> GrammarRule:
        if not "syn" in simple_rule:
            raise Exception("A rule must contain a 'syn' value")

        antecedent, consequents = self.parse_syntax(simple_rule["syn"], write_rules)

        sem = None
        if not write_rules:
            if "sem" in simple_rule:
                sem = simple_rule["sem"]

        condition = None
        if write_rules:
            if "if" in simple_rule:
                text = simple_rule["if"]
                if not isinstance(text, str):
                    raise Exception(f"The 'if' value must be a string: {simple_rule['syn']}")
                condition = self.condition_parser.parse_condition(text)

        ref = None
        if "ref" in simple_rule:
            ref = simple_rule["ref"]

        list_element = None
        if write_rules:
            if "list_element" in simple_rule:
                list_element = simple_rule["list_element"]

        list_combine = None
        if write_rules:
            if "list_combine" in simple_rule:
                list_combine = simple_rule["list_combine"]

        format = None
        if write_rules:
            if "format" in simple_rule:
                format = simple_rule["format"]

        post = None
        if write_rules:
            if "post" in simple_rule:
                post = simple_rule["post"]

        combine = None
        if write_rules:
            if "combine" in simple_rule:
                combine = simple_rule["combine"]

        boost = 0
        if "boost" in simple_rule:
            boost = simple_rule["boost"]

        return GrammarRule(
            antecedent,
            consequents,
            sem=sem,
            condition=condition,
            ref=ref,
            format=format,
            post=post,
            combine=combine,
            list_element=list_element,
            list_combine=list_combine,
            boost=boost,
        )

    def parse_syntax(self, syntax: str, write_rules: bool):

        tokens = re.findall(self.re_tokens, syntax)

        pos = 0
        antecedent, new_pos = self.parse_constituent(tokens, pos)
        if not antecedent:
            raise Exception("Could not parse antecedent: " + syntax)
        pos = new_pos

        token, new_pos = self.parse_token(tokens, pos)
        if token != "->":
            raise Exception("Missing -> operator in 'syn' value: " + syntax)
        pos = new_pos

        consequents = []
        while True:

            atom, new_pos = self.parse_constituent(tokens, pos)
            if atom:
                if atom.implied_syntactic_functions:
                    raise Exception("A function before a variable is only allowed on the left-hand side: " + syntax)

                pos = new_pos
                consequents.append(atom)

                if write_rules:
                    found, new_pos = self.parse_optional_marker(tokens, pos)
                    if found:
                        pos = new_pos
                        atom.optional = True

            else:

                regexp, new_pos = self.parse_regexp(tokens, pos)
                if regexp:
                    pos = new_pos
                    atom = RuleConstituent(regexp, [], POS_TYPE_REG_EXP)
                    consequents.append(atom)
                else:

                    string, new_pos = self.parse_string(tokens, pos)
                    if not string:
                        break

                    pos = new_pos
                    optional = False
                    found, new_pos = self.parse_optional_marker(tokens, pos)
                    if found:
                        pos = new_pos
                        optional = True

                    atom = RuleConstituent(string, [], POS_TYPE_WORD_FORM, optional=optional)
                    consequents.append(atom)

            token, new_pos = self.parse_token(tokens, pos)
            if token == "+":
                pos = new_pos
            elif token == "~":
                atom = RuleConstituent(" ", [], POS_TYPE_WORD_FORM, optional=True, separator=True)
                consequents.append(atom)
                pos = new_pos
            else:
                if pos < len(tokens):
                    atom = RuleConstituent(" ", [], POS_TYPE_WORD_FORM, separator=True)
                    consequents.append(atom)

        if pos != len(tokens):
            raise Exception("Could not complete parsing the consequents: " + syntax)

        if self.count_subjects(antecedent, consequents) > 1:
            raise Exception("A rule can have only one subject; give the nested clause its own rule: " + syntax)

        return antecedent, consequents

    def count_subjects(self, antecedent: RuleConstituent, consequents: list[RuleConstituent]) -> int:
        count = 0
        if SYN_FUNCTION_SUBJECT in antecedent.implied_syntactic_functions:
            count += 1
        for consequent in consequents:
            if consequent.syntactic_function == SYN_FUNCTION_SUBJECT:
                count += 1
        return count

    def parse_variable(self, tokens: list[str], pos: int):
        token, new_pos = self.parse_token(tokens, pos)
        if token is None:
            return None, 0

        if re.match(self.re_variable, token):
            pos = new_pos
            return token, pos

        # each `_` is a different variable; the name also differs from the ones in the condition of the rule
        if token == ANONYMOUS:
            return f"_syn{pos}", new_pos

        return None, 0

    def parse_regexp(self, tokens: list[str], pos: int):
        token, new_pos = self.parse_token(tokens, pos)
        if not token:
            return None, 0

        if token[0] == "/":
            pos = new_pos
            return token[1:-1].replace("\\/", "/"), pos

        return None, 0

    def parse_string(self, tokens: list[str], pos: int):
        token, new_pos = self.parse_token(tokens, pos)
        if not token:
            return None, 0

        if token[0] == "'":
            pos = new_pos
            return token[1:-1].replace("\\'", "'"), pos

        if token[0] == '"':
            pos = new_pos
            return token[1:-1].replace('\\"', '"'), pos

        return None, 0

    def parse_constituent(self, tokens: list[str], pos: int):
        # `sub:np(E1)`
        syntactic_function, pos = self.parse_syntactic_function(tokens, pos)

        predicate, new_pos = self.parse_identifier(tokens, pos)
        if not predicate:
            return None, 0
        pos = new_pos

        open, new_pos = self.parse_token(tokens, pos)
        if open != "(":
            return None, 0
        pos = new_pos

        terms = []
        implied_syntactic_functions = {}
        while True:

            # `tell(sub:E1, E2) -> ...`
            implied_syntactic_function, pos = self.parse_syntactic_function(tokens, pos)

            term, new_pos = self.parse_variable(tokens, pos)
            if not term:
                break
            pos = new_pos
            terms.append(term)
            if implied_syntactic_function:
                if implied_syntactic_function in implied_syntactic_functions:
                    raise Exception(f"Function '{implied_syntactic_function}' is used twice in '{predicate}'")
                implied_syntactic_functions[implied_syntactic_function] = term

            comma, new_pos = self.parse_token(tokens, pos)
            if comma != ",":
                break
            pos = new_pos

        open, new_pos = self.parse_token(tokens, pos)
        if open != ")":
            return None, 0
        pos = new_pos

        return (
            RuleConstituent(
                predicate,
                terms,
                POS_TYPE_RELATION,
                syntactic_function=syntactic_function,
                implied_syntactic_functions=implied_syntactic_functions,
            ),
            pos,
        )

    # optional function: `sub:`, `obj:`
    def parse_syntactic_function(self, tokens: list[str], pos: int):
        identifier, new_pos = self.parse_identifier(tokens, pos)
        if identifier:
            colon, new_pos = self.parse_token(tokens, new_pos)
            if colon == ":":
                return identifier, new_pos

        return None, pos

    def parse_identifier(self, tokens: list[str], pos: int):
        token, new_pos = self.parse_token(tokens, pos)
        if not token:
            return None, 0

        if re.match(self.re_identifier, token):
            pos = new_pos
            return token, pos

        return None, 0

    def parse_optional_marker(self, tokens: list[str], pos: int):
        token, new_pos = self.parse_token(tokens, pos)
        if not token:
            return False, 0

        if token == "?":
            pos = new_pos
            return True, pos

        return False, 0

    def parse_token(self, tokens: list[str], pos: int):
        if pos >= len(tokens):
            return None, 0

        return tokens[pos], pos + 1
