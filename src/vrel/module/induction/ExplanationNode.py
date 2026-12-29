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
    # the event or state that shows that this goal exists, like "he said he wanted it"; applies to goals only
    # unlike a goal with a cause, this goal can have a purpose as well
    origin: ExplanationNode | None
    # nothing in the story has been interpreted as this node yet; applies to plans only
    is_expected: bool
    # what became of the goal or plan; None: not known (yet)
    outcome: str | None
    # the plan that led to the outcome; it can be the plan of another actor
    outcome_plan: ExplanationNode | None

    def __init__(self, id: int, atom: Atom | None):
        self.id = id
        self.atom = atom
        self.parent = None
        self.cause = None
        self.origin = None
        self.is_expected = False
        self.outcome = None
        self.outcome_plan = None

    # the state of goal(Holder, State), or the action of plan(Action)
    def get_content(self) -> list[Atom]:
        return self.atom.arguments[-1]

    def set_outcome(self, outcome: str, plan: ExplanationNode):
        self.outcome = outcome
        self.outcome_plan = plan
