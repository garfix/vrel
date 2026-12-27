from dataclasses import dataclass


@dataclass(frozen=True)
class Mention:
    """
    An entity is mentioned in a sentence, with a syntactic function
    """

    sentence_number: int
    syntactic_function: str
