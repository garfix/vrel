import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.dsl.SimpleInferenceRuleParser import SimpleInferenceRuleParser
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.module.DeductionModule import DeductionModule
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.GoalNode import FULFILLED
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.PlanNode import FAILED, PlanNode

JOHN = Id("John", "person")
BILL = Id("Bill", "person")
BICYCLE = Id("bicycle", "thing")

# the events of Wilensky's bicycle story; the first argument is the event itself
EVENTS = {
    "want": [JOHN, BICYCLE],
    "walk_over": [JOHN, BILL],
    "ask": [JOHN, BILL, BICYCLE],
    "refuse": [BILL],
    "offer_money": [JOHN, BILL, BICYCLE],
    "threaten": [JOHN, BILL, BICYCLE],
    "give": [BILL, JOHN, BICYCLE],
    "leave": [JOHN],
}

RULES = """
    goal(E1, have(C1, E1, E3)) => want(C2, E1, E3).

    # being near someone is needed for some plan to get something from them
    goal(E1, be_near(C1, E1, E2)) => plan() => goal(E1, have(C2, E1, E3)).
    plan(walk_to(C1, E1, E2)) => goal(E1, be_near(C2, E1, E2)).
    walk_over(C1, E1, E2) => plan(walk_to(C2, E1, E2)).

    # three plans to get something
    plan(request(C1, E1, E2, E3)) => goal(E1, have(C2, E1, E3)).
    ask(C1, E1, E2, E3) => plan(request(C2, E1, E2, E3)).
    plan(bargain(C1, E1, E2, E3)) => goal(E1, have(C2, E1, E3)).
    offer_money(C1, E1, E2, E3) => plan(bargain(C2, E1, E2, E3)).
    plan(force(C1, E1, E2, E3)) => goal(E1, have(C2, E1, E3)).
    threaten(C1, E1, E2, E3) => plan(force(C2, E1, E2, E3)).

    # the responses
    goal(E2, keep(C1, E2, E3, E1)) => demand(C2, E1, E2, E3).
    plan(decline(C1, E2, E1, E3)) => goal(E2, keep(C2, E2, E3, E1)).
    refuse(C1, E2) => plan(decline(C2, E2, E1, E3)).
    goal(E2, not(hurt(C1, E2))) => danger(C2, E1, E2, E3).
    plan(comply(C1, E2, E1, E3)) => goal(E2, not(hurt(C2, E2))).
    give(C1, E2, E1, E3) => plan(comply(C2, E2, E1, E3)).

    goal(E1, not(caught(C1, E1))) => danger(C2, E1, E2, E3).
    leave(C1, E1) => plan(escape(C2, E1)).
    plan(escape(C1, E1)) => goal(E1, not(caught(C2, E1))).
"""

DEDUCTIONS = """
    be_near(C1, E1, E2) :- plan(walk_to(C2, E1, E2)).
    keep(C1, E1, E3, E2) :- plan(decline(C2, E1, E2, E3)).
    have(C1, E2, E3) :- plan(comply(C2, E1, E2, E3)).

    demand(C1, E1, E2, E3) :- plan(request(C1, E1, E2, E3)).
    demand(C1, E1, E2, E3) :- plan(bargain(C1, E1, E2, E3)).
    danger(C1, E1, E2, E3) :- plan(force(C1, E1, E2, E3)).

    fail(request(C1, E1, E2, E3)) :- plan(decline(C2, E2, E1, E3)).
    fail(bargain(C1, E1, E2, E3)) :- plan(decline(C2, E2, E1, E3)).
"""


class EventModule(PlainReadWriteModule):
    def __init__(self) -> None:
        super().__init__()
        for predicate, arguments in EVENTS.items():
            self.add_event(predicate, len(arguments) + 1)
        self.add_event("goal", 2)
        self.add_event("plan", 1)

    def add_event(self, predicate: str, argument_count: int):
        parameters = [Parameter(f"argument{i}", None) for i in range(argument_count)]
        self.add_relation(Relation(predicate, parameters=parameters, query_function=self.common_query))

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.query(context.relation, arguments)


class ModelContext:
    """
    The part of the execution context that the analyzer uses
    """

    def __init__(self, model: Model) -> None:
        self.model = model
        self.solver = Solver(model)


class TestFailingPlan(unittest.TestCase):
    """
    Tests failing plans, as described in docs/techniques/plan-analysis.md
    """

    def tell(self, *events: str) -> PlanAnalyzer:
        event_memory = EventModule()
        deductions = DeductionModule(SimpleInferenceRuleParser().parse_rules(DEDUCTIONS))
        model = Model([event_memory, deductions, SameAsModule()])
        rules = SimpleInferenceRuleParser().parse_induction_rules(RULES)

        analyzer = PlanAnalyzer(model, event_memory)
        for i, event in enumerate(events):
            atom = Atom(event, Id(str(i), "event"), *EVENTS[event])
            analyzer.analyze([Atom("reading", [atom], [])], rules, ModelContext(model))
        return analyzer

    def find(self, analyzer: PlanAnalyzer, predicate: str) -> list:
        """
        Returns the goals and plans with this content
        """
        nodes = []
        for node in analyzer.nodes:
            if node.atom is not None and node.atom.predicate in ["goal", "plan"]:
                if node.get_content()[0].predicate == predicate:
                    nodes.append(node)
        return nodes

    def test_story(self):
        analyzer = self.tell(
            "want", "walk_over", "ask", "refuse", "offer_money", "refuse", "threaten", "give", "leave"
        )

        # one goal, with three plans
        (have,) = self.find(analyzer, "have")
        (request,) = self.find(analyzer, "request")
        (bargain,) = self.find(analyzer, "bargain")
        (force,) = self.find(analyzer, "force")
        self.assertEqual(analyzer.get_children(have, PlanNode), [request, bargain, force])
        self.assertEqual([request.outcome, bargain.outcome, force.outcome], [FAILED, FAILED, None])

        # each refusal is a response to the latest request
        keep1, keep2 = self.find(analyzer, "keep")
        self.assertIs(keep1.cause, request)
        self.assertIs(keep2.cause, bargain)

        # the threat works
        hurt = self.find(analyzer, "not")[0]
        self.assertIs(hurt.cause, force)
        self.assertEqual(have.outcome, FULFILLED)
        self.assertIs(have.outcome_plan, self.find(analyzer, "comply")[0])

        # the goal of the threat is finished, but the threat is still a reason to leave
        escape = self.find(analyzer, "escape")[0]
        self.assertIs(escape.parent.cause, force)

    def test_unknown_plan(self):
        """
        John walked over for some plan. It turns out to be asking.
        """
        analyzer = self.tell("want", "walk_over")
        (be_near,) = self.find(analyzer, "be_near")
        self.assertIsNone(be_near.parent.atom)

        analyzer = self.tell("want", "walk_over", "ask")
        (be_near,) = self.find(analyzer, "be_near")
        (request,) = self.find(analyzer, "request")
        self.assertIs(be_near.parent, request)
        self.assertFalse(request.is_expected)

    def test_new_plan_after_failure(self):
        """
        When the request has failed, walking over again is a part of a new plan
        """
        analyzer = self.tell("want", "walk_over", "ask", "refuse", "walk_over")
        near1, near2 = self.find(analyzer, "be_near")
        (have,) = self.find(analyzer, "have")
        self.assertEqual(near1.parent.outcome, FAILED)
        self.assertIsNot(near1.parent, near2.parent)
        self.assertTrue(near2.parent.is_expected)
        self.assertIs(near2.parent.parent, have)

    def test_nothing_to_refuse(self):
        analyzer = self.tell("want", "refuse")
        self.assertEqual(self.find(analyzer, "decline"), [])
