from vrel.core.constants import NO_SENTENCE, NOT_UNDERSTOOD, UNKNOWN_WORD


def get_en_us_write_grammar():
    return [
        {"syn": "s() -> 'Sorry, I don\\'t understand'", "if": f"last_output('{NOT_UNDERSTOOD}')"},
        {"syn": "s() -> 'No sentence given'", "if": f"last_output('{NO_SENTENCE}')"},
        {
            "syn": "s() -> 'Could not understand:' literal(E1)",
            "if": f"last_output('{UNKNOWN_WORD}', E1)",
        },
    ]
