def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> 'Name not found:' literal(E1)",
            "if": "last_output('name_not_found', E1)",
        }
    ]
