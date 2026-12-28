from __future__ import annotations

from vrel.entity.Atom import Atom


class ExplanationNode:
    id: int
    # the purpose: the plan or goal of the same actor that this node is a part of
    parent: ExplanationNode | None
    # the event or state that gave rise to this node; it can be the action of another actor
    cause: ExplanationNode | None

    def __init__(self, id: int):
        self.id = id
        self.parent = None
        self.cause = None

    def get_atom(self) -> Atom:
        raise Exception("Not implemented")

    def set_atom(self, atom: Atom):
        raise Exception("Not implemented")

    def get_subepisodes(self) -> list[int]:
        raise Exception("Not implemented")
