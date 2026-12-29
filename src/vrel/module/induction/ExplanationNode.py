from __future__ import annotations

from vrel.entity.Atom import Atom


class ExplanationNode:
    id: int
    # the event, plan or goal itself; None: a plan, but not known which one
    atom: Atom | None
    # the purpose: the plan or goal of the same actor that this node is a part of
    parent: ExplanationNode | None
    # the event or state that gave rise to this node; it can be the action of another actor
    cause: ExplanationNode | None
    # nothing in the story has been interpreted as this node yet; applies to plans only
    is_expected: bool
    # what became of the goal or plan; None: not known (yet)
    outcome: str | None

    def __init__(self, id: int, atom: Atom | None):
        self.id = id
        self.atom = atom
        self.parent = None
        self.cause = None
        self.is_expected = False
        self.outcome = None
