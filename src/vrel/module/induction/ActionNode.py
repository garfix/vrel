from vrel.module.induction.ExplanationNode import ExplanationNode


class ActionNode(ExplanationNode):
    def __repr__(self):
        return f"Action {self.id} {self.atom}"
