from dataclasses import dataclass
from vrel.entity.Atom import Atom
from vrel.entity.InductionRule import InductionRule
from vrel.module.induction.PlanNode import PlanNode


@dataclass(frozen=True)
class Prediction:
    """
    The last step in an explanation: the subject is explained by something that is known
    """

    subject: list[Atom]
    rule: InductionRule
    fact: list[Atom]
    # the plan in the rule; None: there is none, or it is not known which one
    plan: Atom | None
    # the plan for the known goal that the subject fits in, if the rule contains a plan; None: this is a new plan
    plan_node: PlanNode | None
    # these give values to the same variables; the values are the same entities
    bindings: list[dict]
