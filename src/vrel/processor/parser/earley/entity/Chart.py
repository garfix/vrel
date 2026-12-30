from vrel.core.constants import DELTA, GAMMA, POS_TYPE_RELATION
from vrel.entity.GrammarRule import GrammarRule
from vrel.entity.RuleConstituent import RuleConstituent
from vrel.entity.OrderedSet import OrderedSet
from .ChartState import ChartState


class Chart:
    root_category: str
    root_variables: list[str]
    text: str
    # the states, in order of creation, indexed by end char index
    states: list[OrderedSet[ChartState]]
    # the incomplete states, indexed by what they need to continue:
    # (end char index, predicate, number of arguments, position type)
    waiting_states: dict[tuple, list[ChartState]]


    def __init__(self, text: str) -> None:
        self.text = text
        self.states = [OrderedSet() for _ in range(len(text) + 1)]
        self.waiting_states = {}


    def build_incomplete_gamma_state(self):
        return ChartState(
            GrammarRule(
                RuleConstituent(GAMMA, ["G"], POS_TYPE_RELATION),
                [RuleConstituent(DELTA, ["D"], POS_TYPE_RELATION)],
            ),
            1, 0, 0)


    def build_complete_gamma_state(self):
        return ChartState(
            GrammarRule(
                RuleConstituent(GAMMA, ["G"], POS_TYPE_RELATION),
                [RuleConstituent(DELTA, ["D"], POS_TYPE_RELATION)],
            ),
            2, 0, len(self.text))


    def enqueue(self, state: ChartState):
        states = self.states[state.end_char_index]
        if state in states:
            return

        states.add(state)

        if not state.is_complete():
            next_consequent = state.rule.consequents[state.dot_position - 1]
            key = self.create_key(state.end_char_index, next_consequent)
            if key not in self.waiting_states:
                self.waiting_states[key] = []
            self.waiting_states[key].append(state)


    def find_waiting_states(self, char_index: int, constituent: RuleConstituent) -> list[ChartState]:
        """
        Finds the states that end at `char_index`, and need `constituent` to continue
        """
        return self.waiting_states.get(self.create_key(char_index, constituent), [])


    def create_key(self, char_index: int, constituent: RuleConstituent) -> tuple:
        return (char_index, constituent.predicate, len(constituent.arguments), constituent.position_type)
