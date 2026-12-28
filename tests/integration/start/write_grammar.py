from vrel.core.constants import E1


def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> np(E1)",
            "if": "last_output('list', E1)",
            "list_element": E1,
            "list_combine": lambda nps: ", ".join(nps),
        },
        {
            "syn": "s() -> 'See you later!'",
            "if": "last_output('close_conversation')",
        },
        # noun phrases
        {"syn": "np(E1) -> literal(Name)", "if": "name(E1, Name)"},
        {"syn": "np(E1) -> literal(E1)"},
    ]
