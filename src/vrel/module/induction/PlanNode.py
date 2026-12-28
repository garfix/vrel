from vrel.entity.Atom import Atom
from vrel.module.induction.ExplanationNode import ExplanationNode


class PlanNode(ExplanationNode):
    """
    unknown:     plan = None, is_expected = True      there is a plan, but not known which one
    expected:    plan = atom, is_expected = True      no event has been interpreted as this plan yet
    recognized:  plan = atom, is_expected = False
    """

    plan: Atom | None

    def __init__(self, id: int, plan: Atom | None, is_expected: bool = False):
        super().__init__(id)
        self.plan = plan
        self.is_expected = is_expected

    def get_atom(self) -> Atom | None:
        return self.plan

    # an event has been interpreted as this plan
    def recognize(self, plan: Atom):
        self.plan = plan
        self.is_expected = False

    def __repr__(self):
        return f"Plan {self.id} {self.plan}\n expected: {self.is_expected}"
