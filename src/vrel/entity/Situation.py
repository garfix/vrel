from vrel.entity.Atom import Atom
from vrel.entity.Relation import Relation
from vrel.interface.SomeModule import SomeModule


class Situation:
    """
    What is taken to be true while solving: only these facts, instead of the facts that are stored in some modules.
    All other knowledge in the model, like the rules, still applies.
    """

    # the facts, by predicate
    facts: dict[str, list[Atom]]
    # the modules whose facts are left out
    modules: list[SomeModule]

    def __init__(self, facts: list[Atom], modules: list[SomeModule]) -> None:
        self.modules = modules
        self.facts = {}
        for fact in facts:
            if fact.predicate not in self.facts:
                self.facts[fact.predicate] = []
            self.facts[fact.predicate].append(fact)

    def get_facts(self, predicate: str) -> list[Atom]:
        return self.facts[predicate] if predicate in self.facts else []

    # is this a relation of a module whose facts are left out?
    def replaces(self, relation: Relation) -> bool:
        for module in self.modules:
            if module.get_relation(relation.predicate) is relation:
                return True
        return False
