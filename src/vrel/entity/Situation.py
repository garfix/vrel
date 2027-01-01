from __future__ import annotations

from vrel.entity.Atom import Atom


class Situation:
    """
    What is taken to be true while solving, other than what is stored: some facts are added, and some are removed.
    All other knowledge in the model, like the rules, still applies.
    """

    # the facts that are added, by predicate
    added: dict[str, list[Atom]]
    # the facts that are not true, by predicate
    removed: dict[str, list[Atom]]

    def __init__(self, facts: list[Atom] = []) -> None:
        self.added = {}
        self.removed = {}
        for fact in facts:
            self.add(fact)

    def copy(self) -> Situation:
        situation = Situation()
        situation.added = {predicate: list(facts) for predicate, facts in self.added.items()}
        situation.removed = {predicate: list(facts) for predicate, facts in self.removed.items()}
        return situation

    def add(self, fact: Atom):
        self.move(fact, self.removed, self.added)

    def remove(self, fact: Atom):
        self.move(fact, self.added, self.removed)

    def move(self, fact: Atom, source: dict, target: dict):
        if fact in source.get(fact.predicate, []):
            source[fact.predicate].remove(fact)
        if fact not in target.setdefault(fact.predicate, []):
            target[fact.predicate].append(fact)
