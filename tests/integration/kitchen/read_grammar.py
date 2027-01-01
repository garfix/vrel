from vrel.core.constants import E1
from vrel.entity.Atom import Atom
from vrel.entity.Variable import Variable

Action, Step, State = Variable("Action"), Variable("Step"), Variable("State")


def get_read_grammar():
    return [
        {"syn": "s(E1) -> 'how' 'do' 'you' make(E1)+'?'", "sem": lambda make: Atom("intent_how", [make])},
        {"syn": "s(E1) -> make(E1)+'.'", "sem": lambda make: Atom("intent_command", [make])},
        {
            "syn": "s(E1) -> 'what' noun(E1) 'are' state(E1)+'?'",
            "sem": lambda noun, state: Atom("intent_list", E1, [noun, state]),
        },
        # this can be seen in the steps: look at each of them
        {
            "syn": "s(E1) -> 'what' noun(E1) 'would' 'i' 'get' 'dirty' 'if' 'i' make(E1)+'?'",
            "sem": lambda noun, make: Atom(
                "intent_list",
                E1,
                [
                    Atom("part", [make], Step),
                    Atom("starts", Step, State),
                    Atom("$unification", State, [Atom("dirty", E1)]),
                    noun,
                ],
            ),
        },
        # this is about the end state: imagine that it is done
        {
            "syn": "s(E1) -> 'what' noun(E1) 'would' 'be' 'left' state(E1) 'after' 'i' make(E1)+'?'",
            "sem": lambda noun, state, make: Atom(
                "intent_list", E1, [Atom("suppose", [Atom("perform", [make])], [noun, state])]
            ),
        },
        {"syn": "make(E1) -> 'make' product(E1)", "sem": lambda product: Atom("make", "you", product)},
        {"syn": "make(E1) -> 'made' product(E1)", "sem": lambda product: Atom("make", "you", product)},
        {"syn": "product(E1) -> 'cookies'", "sem": lambda: "cookies"},
        {"syn": "product(E1) -> 'soup'", "sem": lambda: "soup"},
        {"syn": "noun(E1) -> 'utensils'", "sem": lambda: Atom("utensil", E1)},
        {"syn": "state(E1) -> 'on' 'the' 'counter'", "sem": lambda: Atom("at", E1, "counter")},
        {"syn": "state(E1) -> 'dirty'", "sem": lambda: Atom("dirty", E1)},
    ]
