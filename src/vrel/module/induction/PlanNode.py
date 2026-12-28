from typing import TYPE_CHECKING
from vrel.entity.Atom import Atom
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.GoalNode import GoalNode

if TYPE_CHECKING:
    from vrel.module.induction.GoalNode import GoalNode
    from vrel.module.induction.ActionNode import ActionNode
    from vrel.module.induction.PlanNode import PlanNode


def is_unknown_plan(plan: Atom) -> bool:
    return plan.predicate == "plan" and len(plan.arguments) == 0


class PlanNode(ExplanationNode):
    plan: Atom
    subepisodes: list["GoalNode"]
    actions: list["ActionNode"]
    potential_plans: list[Atom]

    def __init__(self, id: int, plan: Atom):
        super().__init__(id)
        self.plan = plan
        self.subepisodes = []
        self.actions = []
        self.potential_plans = []

    def get_atom(self) -> Atom:
        return self.plan

    def set_atom(self, atom: Atom):
        self.plan = atom

    def add_subepisode(self, child_id: int):
        self.subepisodes.append(child_id)

    def add_action(self, child_id: int):
        self.actions.append(child_id)

    def add_potential_plan(self, plan: Atom):
        self.potential_plans.append(plan)

    def set_potential_plan(self, plan: Atom):
        self.potential_plans = [plan]

    # is it known that there is a plan, but not which one? a rule expresses this as `plan()`
    def is_unknown(self):
        return self.is_empty() and len(self.potential_plans) > 0 and is_unknown_plan(self.potential_plans[0])

    def is_empty(self):
        return self.plan.predicate == "plan" and self.plan.arguments[0] == "variable"

    def get_subepisodes(self) -> list[int]:
        return self.subepisodes

    def get_actions(self) -> list[int]:
        return self.actions

    def get_potential_plans(self) -> list[Atom]:
        return self.potential_plans

    def __repr__(self):
        return f"Plan {self.id} {self.plan}\n subepisodes: {self.subepisodes}\n actions: {self.actions}\n potential plans: {self.potential_plans}"
