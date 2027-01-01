from vrel.entity.Atom import Atom
from vrel.entity.Relation import Relation
from vrel.interface.SomeModule import SomeModule


class Premises:
    """
    The facts from which a conclusion is drawn: what follows from just these facts?
    They are used instead of the facts in some modules. All other knowledge in the model, like the rules, still applies.
    """

    facts: list[Atom]
    # the modules whose facts are not used
    modules: list[SomeModule]

    def __init__(self, facts: list[Atom], modules: list[SomeModule]) -> None:
        self.facts = facts
        self.modules = modules

    # is this a relation of a module whose facts are not used?
    def replaces(self, relation: Relation) -> bool:
        for module in self.modules:
            if module.get_relation(relation.predicate) is relation:
                return True
        return False
