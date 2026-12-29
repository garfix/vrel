from vrel.module.induction.ExplanationNode import ExplanationNode


FULFILLED = "fulfilled"


class GoalNode(ExplanationNode):
    def __repr__(self):
        return f"Goal {self.id} {self.atom}\n outcome: {self.outcome}"
