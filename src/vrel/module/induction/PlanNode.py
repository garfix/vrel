from vrel.entity.Atom import Atom
from vrel.module.induction.ExplanationNode import ExplanationNode


FAILED = "failed"


class PlanNode(ExplanationNode):
    """
    unknown:     atom = None, is_expected = True      there is a plan, but not known which one
    expected:    atom = plan, is_expected = True      no event has been interpreted as this plan yet
    recognized:  atom = plan, is_expected = False
    """

    def __init__(self, id: int, atom: Atom | None, is_expected: bool = False):
        super().__init__(id, atom)
        self.is_expected = is_expected

    # an event has been interpreted as this plan
    def recognize(self, atom: Atom):
        self.atom = atom
        self.is_expected = False

    def __repr__(self):
        return f"Plan {self.id} {self.atom}\n expected: {self.is_expected}\n outcome: {self.outcome}"
