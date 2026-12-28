from __future__ import annotations

from vrel.entity.Atom import Atom


class ExplanationNode:
    id: int
    # the purpose: the plan or goal of the same actor that this node is a part of
    parent: ExplanationNode | None
    # the event or state that gave rise to this node; it can be the action of another actor
    cause: ExplanationNode | None
    # nothing in the story has been interpreted as this node yet; applies to plans only
    is_expected: bool

    def __init__(self, id: int):
        self.id = id
        self.parent = None
        self.cause = None
        self.is_expected = False

    def get_atom(self) -> Atom:
        raise Exception("Not implemented")
