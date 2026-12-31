import re
from vrel.core.constants import (
    DELTA,
    POS_TYPE_REG_EXP,
    SENTENCE_CATEGORY,
    TERMINAL,
    TEXT_CATEGORY,
    NO_SENTENCE,
    NOT_UNDERSTOOD,
    POS_TYPE_RELATION,
    POS_TYPE_WORD_FORM,
    UNKNOWN_WORD,
)
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.Grammar import Grammar
from vrel.entity.ProcessResult import ProcessResult
from vrel.entity.RuleConstituent import RuleConstituent
from .entity.Chart import Chart
from .entity.ChartState import ChartState
from .tree_extract import extract_tree_roots
from .unknown_word import find_unknown_word


class EarleyParser:
    """
    An implementation of Earley's top-down chart parsing algorithm as described in
    "Speech and Language Processing" (first edition) - Daniel Jurafsky & James H. Martin (Prentice Hall, 2000)
    """

    def parse(self, grammar_rules: Grammar, text: str) -> ProcessResult:

        chart = self.buildChart(grammar_rules, text)

        roots = extract_tree_roots(chart)

        error = ""
        args = []

        if len(roots) == 0:

            nextWord = find_unknown_word(chart)

            if nextWord != "":
                error = UNKNOWN_WORD
                args = [nextWord]
            elif len(text) == 0:
                error = NO_SENTENCE
            else:
                error = NOT_UNDERSTOOD

        return ProcessResult(products=roots, error_type=error, error_args=args)

    def buildChart(self, grammar_rules: Grammar, text: str):
        """
        The body of Earley's algorithm
        """

        chart = Chart(text)
        charCount = len(text)

        # gamma(G) -> delta(D)
        chart.enqueue(chart.build_incomplete_gamma_state())

        # delta(D) -> text()
        rule = GrammarRule(
            RuleConstituent(DELTA, ["D"], POS_TYPE_RELATION),
            [RuleConstituent(TEXT_CATEGORY, [], POS_TYPE_RELATION)],
        )
        chart.enqueue(ChartState(rule, 1, 0, 0))

        grammar_rules = self.add_text_rules(grammar_rules)

        for i in range(charCount + 1):

            # new states may be added to this list while it is being processed
            j = 0
            while j < len(chart.states[i]):

                # a state is a is_complete entry in the chart (rule, dot_position, start_char_index, end_char_index)
                state = chart.states[i][j]

                # check if the entry is parsed completely
                if not state.is_complete():

                    next_consequent = state.rule.consequents[state.dot_position - 1]
                    if next_consequent.position_type == POS_TYPE_RELATION:
                        # add all entries that have this category as their antecedent
                        self.predict(grammar_rules, chart, state)
                    elif i < charCount:
                        # add a completed entry to the chart for the word at this position
                        self.scan(chart, state)
                else:

                    # proceed all other entries in the chart that have this entry's antecedent as their next consequent
                    self.complete(chart, state)

                j += 1

        return chart

    def add_text_rules(self, grammar: Grammar) -> Grammar:
        """
        Returns a copy of the grammar, with the rules that tell that a text consists of sentences:

        text() -> s(P1)
        text() -> s(P1) text()

        and the same for sentences with another number of arguments
        """
        if TEXT_CATEGORY in grammar.index:
            raise Exception(f"The category '{TEXT_CATEGORY}' is built in, and can't be used in a read grammar")

        text_grammar = Grammar([])
        text_grammar.index = grammar.index.copy()

        text = RuleConstituent(TEXT_CATEGORY, [], POS_TYPE_RELATION)
        space = RuleConstituent(" ", [], POS_TYPE_WORD_FORM, separator=True)
        for argument_count in grammar.find_argument_counts(SENTENCE_CATEGORY):
            variables = ["P" + str(i) for i in range(1, argument_count + 1)]
            sentence = RuleConstituent(SENTENCE_CATEGORY, variables, POS_TYPE_RELATION)
            text_grammar.add_rule(GrammarRule(text, [sentence]))
            text_grammar.add_rule(GrammarRule(text, [sentence, space, text]))

        return text_grammar

    def predict(self, grammar_rules: Grammar, chart: Chart, state: ChartState):
        """
        Adds all entries to the chart that have the current consequent of $state as their antecedent.
        """

        consequentIndex = state.dot_position - 1
        nextConsequent = state.rule.consequents[consequentIndex]
        next_consequent_variables = state.rule.consequents[consequentIndex].arguments
        end_char_index = state.end_char_index

        # the predicted states only depend on the category and the position, so predict them just once:
        # for the first state that waits for this category
        if chart.find_waiting_states(end_char_index, nextConsequent)[0] is not state:
            return

        for rule in grammar_rules.find_rules(nextConsequent.predicate, len(next_consequent_variables)):

            predicted_state = ChartState(rule, 1, end_char_index, end_char_index)
            if self.can_continue(chart, predicted_state):
                chart.enqueue(predicted_state)

    def scan(self, chart: Chart, state: ChartState):
        """
        If the current consequent in state (which non-abstract, like noun, verb, adjunct) is one
        of the parts of speech associated with the current word in the sentence,
        then a new, completed, entry is added to the chart: (cat => word)
        """

        next_consequent = state.rule.consequents[state.dot_position - 1]
        end_char_index = state.end_char_index

        # match a regular expression over multiple tokens
        if next_consequent.position_type == POS_TYPE_REG_EXP:
            word = self.perform_regexp(chart.text, end_char_index, next_consequent.predicate)
            if word is not None:
                for i in range(1, len(word) + 1):
                    sub_word = word[0:i]
                    sem = self.create_semantic_function_for_scanned_state(sub_word)
                    # todo check if match regexp
                    self.add_scanned_state(chart, state, sub_word, sem)

        # match a string constant over multiple tokens; the look-ahead has already checked that it is there
        if next_consequent.position_type == POS_TYPE_WORD_FORM:
            self.add_scanned_state(chart, state, next_consequent.predicate, None)

    def create_semantic_function_for_scanned_state(self, word):
        return lambda: word

    def add_scanned_state(self, chart: Chart, state: ChartState, word: str, sem):
        next_consequent = state.rule.consequents[state.dot_position - 1]
        next_variables = state.rule.consequents[state.dot_position - 1].arguments
        end_char_index = state.end_char_index
        length = len(word)
        rule = GrammarRule(
            RuleConstituent(next_consequent.predicate, next_variables, next_consequent.position_type),
            [RuleConstituent(word, [TERMINAL], POS_TYPE_WORD_FORM)],
            sem,
        )

        scanned_state = ChartState(rule, 2, end_char_index, end_char_index + length)
        chart.enqueue(scanned_state)

    def complete(self, chart: Chart, completed_state: ChartState):
        """
        This function is called whenever a state is complete.
        Its purpose is to advance other states.

        For example:
        - this state is NP -> noun, it has been completed
        - now proceed all other states in the chart that are waiting for an NP at the current position
        """

        antecedent = completed_state.rule.antecedent
        for charted_state in chart.find_waiting_states(completed_state.start_char_index, antecedent):

            # create a new state that is a dot-advancement of an older state
            advanced_state = ChartState(
                charted_state.rule,
                charted_state.dot_position + 1,
                charted_state.start_char_index,
                completed_state.end_char_index,
            )

            # enqueue the new state
            if self.can_continue(chart, advanced_state):
                chart.enqueue(advanced_state)

    def can_continue(self, chart: Chart, state: ChartState) -> bool:
        """
        Look-ahead: a state that needs a word can only continue if that word is there.
        Most rules of the lexicon are rejected here, so they don't end up in the chart
        """
        if state.is_complete():
            return True

        next_consequent = state.rule.consequents[state.dot_position - 1]
        if next_consequent.position_type != POS_TYPE_WORD_FORM:
            return True

        return self.read_word(chart.text, state.end_char_index, next_consequent.predicate)

    def perform_regexp(self, text: str, start_index: int, regexp: str):
        part = text[start_index:]
        result = re.match(regexp, part)
        word = None
        if result:
            word = result.group(0)

        return word

    def read_word(self, text: str, start_index: int, word: str):
        part = text[start_index : start_index + len(word)]
        return part.lower() == word
