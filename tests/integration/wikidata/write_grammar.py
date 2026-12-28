def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> literal(E1)",
            "if": "last_output('report', E1)",
        }
    ]
