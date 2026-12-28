from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.Variable import Variable


class SentenceReferences:
    """
    What is known about the variables in a sentence, while its references are being resolved
    """

    # variable name => the id of the named entity
    name_ids: dict[str, Id]
    # the names of the variables that will be bound when the sentence is executed
    free_variables: list[str]
    # variable name => the referent: a known entity (id), or an entity in the same sentence (variable)
    substitution: dict[str, Id | Variable]
    # unresolved(phrase, candidates): the references with no candidates, or with several
    unresolved: list[Atom]

    def __init__(self, name_ids: dict[str, Id], free_variables: list[str]):
        self.name_ids = name_ids
        self.free_variables = free_variables
        self.substitution = {}
        self.unresolved = []
