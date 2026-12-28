def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> 'OK'",
            "if": "last_output('ok')",
        },
        {
            "syn": "s() -> 'True'",
            "if": "last_output('true')",
        },
        {
            "syn": "s() -> 'False'",
            "if": "last_output('false')",
        },
        {
            "syn": "s() -> 'Unable to answer'",
            "if": "last_output('unknown')",
        },
    ]
