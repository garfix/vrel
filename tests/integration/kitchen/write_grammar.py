from vrel.core.constants import E1


def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> literal(E1)",
            "if": "last_output('list', E1)",
            "list_element": E1,
            "list_combine": lambda things: ", ".join(things),
        },
        {
            "syn": "s() -> step(E1)",
            "if": "last_output('steps', E1)",
            "list_element": E1,
            "list_combine": lambda steps: ", ".join(steps),
        },
        {"syn": "s() -> 'OK'", "if": "last_output('done')"},
        {"syn": "s() -> 'None that I know of'", "if": "last_output('unknown')"},
        # steps
        {"syn": "step(E1) -> 'put' 'the' literal(E2) place(E3)", "if": "E1 = put(_, E2, E3)"},
        {"syn": "step(E1) -> 'mix' 'the' literal(E2) 'with' 'the' literal(E3)", "if": "E1 = mix(_, E2, E3)"},
        {"syn": "step(E1) -> 'cut' 'the' literal(E2) 'with' 'the' literal(E3)", "if": "E1 = cut(_, E2, E3)"},
        {"syn": "place(E1) -> 'in' 'the' 'sink'", "if": "E1 = 'sink'"},
        {"syn": "place(E1) -> 'on' 'the' 'counter'", "if": "E1 = 'counter'"},
    ]
