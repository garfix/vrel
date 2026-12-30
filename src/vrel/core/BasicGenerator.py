from vrel.core.constants import CATEGORY_FORMAT, CATEGORY_LITERAL, CATEGORY_VALUE, POS_TYPE_WORD_FORM
from vrel.core.functions.terms import bind_variables
from vrel.entity.Atom import Atom
from vrel.entity.Clause import Clause
from vrel.entity.Id import Id
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.Grammar import Grammar
from vrel.entity.SimpleGrammar import SimpleGrammar
from vrel.interface import SomeModel
from vrel.interface.SomeGenerator import SomeGenerator
from vrel.interface.SomeSolver import SomeSolver
from vrel.dsl.SimpleGrammarRulesParser import SimpleGrammarRulesParser


class BasicGenerator(SomeGenerator):

    grammar: Grammar
    model: SomeModel
    solver: SomeSolver

    def __init__(self, model: SomeModel, grammar_rules: list[GrammarRule] = []):

        from vrel.core.Solver import Solver

        self.grammar = Grammar(grammar_rules)
        self.model = model
        self.solver = Solver(model, None)

    def add_grammar_rules(self, rules: SimpleGrammar):
        SimpleGrammarRulesParser().parse_write_grammar(rules, self.grammar)

    def generate_output(self):
        self.model.get_dialog_context().start_output_sentence()
        output = self.generate_node("s", [], False)

        # remove the last output
        self.solver.solve([Atom("clear_output")])

        return output

    def generate_node(self, antecedent_cat: str, antecedent_arguments: list[any], optional: bool) -> list[str]:

        rule, binding = self.find_rule(antecedent_cat, antecedent_arguments)

        if rule is not None:

            if rule.list_element == None:
                result = self.rewrite(rule, binding)
            else:
                result = []
                elements = binding[rule.list_element.name]
                for element in elements:
                    # an atom is always written as a list of atoms
                    if isinstance(element, Atom):
                        element = [element]
                    element_binding = binding | {rule.list_element.name: element}
                    result.append(self.rewrite(rule, element_binding))

                if rule.list_combine:
                    result = rule.list_combine(result)

            return result

        else:
            if not optional:
                if antecedent_cat == "s":
                    raise Exception(f"No output found, or no condition matches the output")
                else:
                    raise Exception(
                        f"No write grammar rule found to rewrite: {antecedent_cat}({antecedent_arguments})".replace(
                            "\n", ""
                        )
                    )

    def rewrite(self, rule: GrammarRule, binding: dict):
        dialog_context = self.model.get_dialog_context()
        outer_clause = dialog_context.output_clause
        outer_participant = dialog_context.output_participant

        if rule.starts_clause():
            dialog_context.output_clause = Clause()
        self.add_participants(rule, binding, dialog_context.output_clause)

        consequent_results = []
        for i, consequent in enumerate(rule.consequents):
            consequent_vals = self.get_consequent_values(rule, i, binding)

            # a phrase without a syntactic function is a part of the phrase around it
            dialog_context.output_participant = outer_participant
            if consequent.is_participant():
                dialog_context.output_participant = consequent_vals[0]

            consequent_result = self.generate_single_consequent(
                rule,
                consequent.predicate,
                consequent_vals,
                rule.consequents[i].position_type,
                consequent.optional,
            )
            consequent_results.append(consequent_result)

            # the reader has now seen this phrase
            if consequent.is_participant() and isinstance(consequent_vals[0], Id):
                dialog_context.add_mention(consequent_vals[0], consequent.syntactic_function)

        # return to the outer clause
        dialog_context.output_clause = outer_clause
        dialog_context.output_participant = outer_participant

        # combine consequent results into a string (or other type)
        if rule.combine:
            # custom combination of consequents: a function that takes all consequent results as arguments
            combined = rule.combine(*consequent_results)
        else:
            # default combination of consequents: convert to string and concatenate, filter out results that return None
            real_results = filter(lambda r: r is not None, consequent_results)
            strings = map(lambda r: str(r), real_results)
            combined = "".join(strings)

        # extra string processing
        post_processed = combined
        if rule.post:
            post_processed = rule.post(combined)

        return post_processed

    def add_participants(self, rule: GrammarRule, binding: dict, clause: Clause):
        for variable in rule.antecedent.implied_syntactic_functions.values():
            clause.add_participant(binding[variable])

        for i, consequent in enumerate(rule.consequents):
            if consequent.is_participant():
                clause.add_participant(self.get_consequent_values(rule, i, binding)[0])

    def get_consequent_values(self, rule: GrammarRule, i: int, binding: dict) -> any:
        consequent_values = []

        consequent = rule.consequents[i]
        for a in range(len(consequent.arguments)):
            if consequent.position_type == POS_TYPE_WORD_FORM:
                consequent_value = ""
            else:
                consequent_variable = consequent.arguments[a]
                if consequent_variable in binding:
                    consequent_value = binding[consequent_variable]
                else:
                    consequent_value = ""

            consequent_values.append(consequent_value)

        return consequent_values

    # the first rule whose condition succeeds, and its binding
    def find_rule(self, antecedent_cat: str, antecedent_arguments: list[any]) -> tuple[GrammarRule | None, dict]:

        for rule in self.grammar.find_rules(antecedent_cat, len(antecedent_arguments)):

            # example rule:
            # syn: s(E1) -> np(E2) vp(E1)
            # if: last_output('declarative', E1, E2)

            # start the binding with the antecedent variables (in the example: E1)
            binding = {}
            for variable, value in zip(rule.antecedent.arguments, antecedent_arguments):
                binding[variable] = value

            # no condition
            if rule.condition is None:
                return rule, binding

            # match the condition; this binds the E2 in the example
            match_bindings = self.solver.solve(bind_variables(rule.condition, binding))
            if len(match_bindings) > 0:
                return rule, binding | match_bindings[0]

        return None, {}

    def generate_single_consequent(
        self,
        rule: GrammarRule,
        category: str,
        arguments: list[any],
        position_type: str,
        optional: bool,
    ) -> list[str]:

        if position_type == POS_TYPE_WORD_FORM:
            result = category
        elif category == CATEGORY_VALUE:
            result = arguments[0]
        elif category == CATEGORY_LITERAL:
            result = arguments[0]
        elif category == CATEGORY_FORMAT:
            result = rule.format(*arguments)
        else:
            result = self.generate_node(category, arguments, optional)

        return result
