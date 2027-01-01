import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, _
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.InferenceRule import InferenceRule
from vrel.entity.Premises import Premises
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Situation import Situation
from vrel.module.DeductionModule import DeductionModule
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.SameAsModule import SameAsModule

BALL = Id("ball", "thing")
IT = Id("it", "thing")
CUBE = Id("cube", "thing")


class PlaceModule(PlainReadWriteModule):
    def __init__(self) -> None:
        super().__init__([Atom("at", BALL, "table"), Atom("at", CUBE, "floor")])
        self.add_relation(
            Relation(
                "at",
                parameters=[Parameter("thing", "thing"), Parameter("place", str)],
                query_function=lambda arguments, context: self.query(context.relation, arguments),
                write_function=lambda arguments, context: self.add_atom(Atom("at", *arguments)),
                remove_function=lambda arguments, context: self.remove_atom(Atom("at", *arguments)),
            )
        )


class TestSituation(unittest.TestCase):
    """
    Tests imagined situations, as described in docs/techniques/hypothetical-situations.md
    """

    def setUp(self):
        rules = [
            # to move a thing, is to remove it from its place, and to place it somewhere else
            InferenceRule(
                Atom("move", E1, E2),
                [Atom("at", E1, _), Atom("leave", E1), Atom("store", [Atom("at", E1, E2)])],
            ),
            InferenceRule(Atom("leave", E1), [Atom("at", E1, E2), Atom("remove", [Atom("at", E1, E2)])]),
            InferenceRule(Atom("together", E1, E2), [Atom("at", E1, "floor"), Atom("at", E2, "floor")]),
        ]
        self.facts = PlaceModule()
        self.model = Model([self.facts, DeductionModule(rules), SameAsModule()])
        self.solver = Solver(self.model)
        self.move = Atom("move", BALL, "floor")

    def test_difference_with_stored_facts(self):
        situation = Situation([Atom("at", BALL, "shelf")])
        situation.remove(Atom("at", BALL, "table"))
        solver = Solver(self.model, situation=situation)

        self.assertEqual(solver.solve([Atom("at", BALL, E1)]), [{"E1": "shelf"}])
        # the other facts are still true
        self.assertEqual(solver.solve([Atom("at", CUBE, E1)]), [{"E1": "floor"}])
        # the removed fact is recognized without its name or place
        self.assertEqual(solver.solve([Atom("at", _, "table")]), [])
        self.assertEqual(solver.solve([Atom("at", E1, _)]), [{"E1": CUBE}, {"E1": BALL}])

    def test_remove_one_of_two(self):
        self.solver.solve([Atom("store", [Atom("at", BALL, "floor")])])
        solver = Solver(self.model, situation=Situation())
        solver.solve([Atom("remove", [Atom("at", CUBE, "floor")])])
        # there is still something on the floor
        self.assertEqual(solver.solve([Atom("at", _, "floor")]), [{}])
        solver.solve([Atom("remove", [Atom("at", BALL, "floor")])])
        self.assertEqual(solver.solve([Atom("at", _, "floor")]), [])

    def test_add_and_remove(self):
        fact = Atom("at", BALL, "table")
        solver = Solver(self.model, situation=Situation())
        for is_true in [False, True, False]:
            if is_true:
                solver.solve([Atom("store", [fact])])
            else:
                solver.solve([Atom("remove", [fact])])
            self.assertEqual(len(solver.solve([fact])), 1 if is_true else 0)
        # the stored fact is still there
        self.assertEqual(self.solver.solve([fact]), [{}])

    def test_suppose(self):
        together = Atom("together", BALL, CUBE)
        self.assertEqual(self.solver.solve([Atom("suppose", [self.move], [together])]), [{}])
        self.assertEqual(self.solver.solve([Atom("suppose", [self.move], [Atom("at", BALL, E1)])]), [{"E1": "floor"}])
        # it was only imagined
        self.assertEqual(self.solver.solve([together]), [])
        self.assertEqual(self.solver.solve([Atom("at", BALL, E1)]), [{"E1": "table"}])

        # an action that is not possible
        move = Atom("move", Id("cone", "thing"), "floor")
        self.assertEqual(self.solver.solve([Atom("suppose", [move], [Atom("at", BALL, E1)])]), [])

    def test_several_actions(self):
        actions = [self.move, Atom("move", BALL, "shelf")]
        self.assertEqual(self.solver.solve([Atom("suppose", actions, [Atom("at", BALL, E1)])]), [{"E1": "shelf"}])

    def test_suppose_within_suppose(self):
        inner = Atom("suppose", [Atom("move", CUBE, "shelf")], [Atom("at", BALL, E1), Atom("at", CUBE, E2)])
        # the inner situation starts with the outer one, and doesn't change it
        query = [inner, Atom("at", CUBE, "floor")]
        self.assertEqual(
            self.solver.solve([Atom("suppose", [self.move], query)]),
            [{"E1": "floor", "E2": "shelf"}],
        )

    def test_suppose_with_premises(self):
        # only the ball on the shelf is considered
        premises = Premises([Atom("at", BALL, "shelf")], [self.facts])
        solver = Solver(self.model, premises=premises)
        query = [Atom("at", E1, E2)]
        self.assertEqual(solver.solve(query), [{"E1": BALL, "E2": "shelf"}])
        # the premises are the start of the situation
        self.assertEqual(solver.solve([Atom("suppose", [self.move], query)]), [{"E1": BALL, "E2": "floor"}])
        self.assertEqual(solver.solve(query), [{"E1": BALL, "E2": "shelf"}])

    def test_perform(self):
        # the same rule changes the stored facts
        self.assertEqual(len(self.solver.solve([self.move])), 1)
        self.assertEqual(self.solver.solve([Atom("at", BALL, E1)]), [{"E1": "floor"}])

    def test_same_entity(self):
        self.solver.solve([Atom("store", [Atom("same_as", BALL, IT)])])
        query = [Atom("at", BALL, E1)]
        self.assertEqual(self.solver.solve([Atom("suppose", [Atom("leave", IT)], query)]), [])
        self.solver.solve([Atom("leave", IT)])
        self.assertEqual(self.solver.solve(query), [])

    def test_errors(self):
        # an unknown predicate is also an error in an imagined situation
        for solver in [self.solver, Solver(self.model, situation=Situation())]:
            for predicate in ["store", "remove"]:
                with self.assertRaisesRegex(Exception, "No relation called 'above'"):
                    solver.solve([Atom(predicate, [Atom("above", BALL, CUBE)])])
        with self.assertRaisesRegex(Exception, "variable"):
            self.solver.solve([Atom("remove", [Atom("at", BALL, E1)])])
        with self.assertRaisesRegex(Exception, "can remove facts"):
            self.solver.solve([Atom("remove", [Atom("together", BALL, CUBE)])])
