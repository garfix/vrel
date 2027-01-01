from vrel.entity.Atom import Atom
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.GoalNode import GoalNode


class ConflictNode(ExplanationNode):
    """
    Two goals conflict, because their plans need the same resource, and there is not enough of it
    atom: conflict(Goal1, Goal2, Resource, Owner)
    """

    goal1: GoalNode
    goal2: GoalNode

    def __init__(self, id: int, atom: Atom, goal1: GoalNode, goal2: GoalNode):
        super().__init__(id, atom)
        self.goal1 = goal1
        self.goal2 = goal2

    def __repr__(self):
        return f"Conflict {self.id} {self.atom}"
