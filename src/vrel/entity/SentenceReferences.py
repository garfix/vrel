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
    # same_as(phrase, referent): the references that are resolved
    identities: list[Atom]
    # the option that is chosen for each reference, in the order of the sentence; 0 for the references beyond the list
    choices: list[int]
    # the number of options that each reference has
    option_counts: list[int]

    def __init__(self, name_ids: dict[str, Id], free_variables: list[str], choices: list[int]):
        self.name_ids = name_ids
        self.free_variables = free_variables
        self.substitution = {}
        self.unresolved = []
        self.identities = []
        self.choices = choices
        self.option_counts = []
