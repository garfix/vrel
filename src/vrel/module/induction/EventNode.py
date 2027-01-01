from vrel.module.induction.ExplanationNode import ExplanationNode


class EventNode(ExplanationNode):
    def __repr__(self):
        return f"Event {self.id} {self.atom}"
