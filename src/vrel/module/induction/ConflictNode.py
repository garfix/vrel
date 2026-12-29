from vrel.entity.Atom import Atom
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.PlanNode import PlanNode


class ConflictNode(ExplanationNode):
    """
    Two goals conflict, because their plans need the same resource, and there is not enough of it
    atom: conflict(Resource, Owner, Person1, State1, Person2, State2)
    """

    plan1: PlanNode
    plan2: PlanNode

    def __init__(self, id: int, atom: Atom, plan1: PlanNode, plan2: PlanNode):
        super().__init__(id, atom)
        self.plan1 = plan1
        self.plan2 = plan2

    def __repr__(self):
        return f"Conflict {self.id} {self.atom}"
