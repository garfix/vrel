import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.clause_check import are_different, can_be_identical

EVENT1 = Id("event1", "entity")
EVENT2 = Id("event2", "entity")
JOHN = Id("John", "entity")
HE = Id("he", "entity")
OWNER = Id("owner", "entity")
FARMER = Id("farmer", "entity")


class TestClauseCheck(unittest.TestCase):

    def setUp(self):
        self.same_as = SameAsModule()
        self.model = Model([self.same_as])
        self.solver = Solver(self.model)

    def test_participants_are_different(self):
        dialog = [Atom("tell", EVENT1, JOHN, OWNER)]
        self.assertTrue(are_different(JOHN, OWNER, dialog, self.same_as))
        self.assertTrue(are_different(OWNER, JOHN, dialog, self.same_as))
        self.assertFalse(can_be_identical({"E1": JOHN}, {"E1": OWNER}, dialog, self.model))
        self.assertTrue(can_be_identical({"E1": JOHN}, {"E2": OWNER}, dialog, self.model))

    def test_oblique(self):
        # John pulled over to a farmer
        dialog = [Atom("pull_over", EVENT1, JOHN), Atom("to", EVENT1, FARMER)]
        self.assertTrue(are_different(JOHN, FARMER, dialog, self.same_as))

    def test_separate_clauses(self):
        # John left. He walked.
        dialog = [Atom("leave", EVENT1, JOHN), Atom("walk", EVENT2, HE)]
        self.assertFalse(are_different(JOHN, HE, dialog, self.same_as))

    def test_variants(self):
        # He told the owner; he is John
        self.solver.solve([Atom("store", [Atom("same_as", HE, JOHN)])])
        dialog = [Atom("tell", EVENT1, HE, OWNER)]
        self.assertTrue(are_different(JOHN, OWNER, dialog, self.same_as))

    def test_reflexive(self):
        # John saw himself
        self.solver.solve([Atom("store", [Atom("same_as", HE, JOHN)])])
        dialog = [Atom("see", EVENT1, JOHN, HE)]
        self.assertFalse(are_different(JOHN, HE, dialog, self.same_as))
