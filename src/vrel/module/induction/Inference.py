from dataclasses import dataclass
from vrel.entity.Atom import Atom
from vrel.entity.InductionRule import InductionRule
from vrel.module.induction.PlanNode import PlanNode


@dataclass(frozen=True)
class Inference:
    """
    A step in an explanation: the subject is explained by something new, that needs an explanation itself
    """

    subject: list[Atom]
    rule: InductionRule
    explanation: list[Atom]
    # the plan that is now expected, if the rule contains a plan; None: not known which one
    plan: Atom | None
    # the plan that was already expected, if the explanation is this plan
    expected_plan: PlanNode | None
    # these give values to the same variables; the values are the same entities
    bindings: list[dict]
