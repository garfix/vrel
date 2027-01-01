import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.interface.SomeModule import SomeModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.name_check import have_different_names

JOHN = Id("John", "person")
BILL = Id("Bill", "person")
HE = Id("he", "entity")
OWNER = Id("owner", "entity")


class NameModule(SomeModule):
    def __init__(self):
        super().__init__()
        self.add_relation(
            Relation(
                "resolve_name",
                parameters=[Parameter("id", "person"), Parameter("name", str)],
                query_function=self.resolve_name,
            )
        )

    def resolve_name(self, arguments: list, context: ExecutionContext) -> list[list]:
        if arguments[0] in [JOHN, BILL]:
            return [[None, arguments[0].id]]
        return []


class TestNameCheck(unittest.TestCase):

    def test_names(self):
        model = Model([NameModule(), SameAsModule()])
        self.assertTrue(have_different_names(JOHN, BILL, model))
        self.assertFalse(have_different_names(JOHN, JOHN, model))
        # the owner can be John
        self.assertFalse(have_different_names(JOHN, OWNER, model))

        # he is John, so he isn't Bill
        Solver(model).solve([Atom("store", [Atom("same_as", HE, JOHN)])])
        self.assertTrue(have_different_names(HE, BILL, model))
        self.assertFalse(have_different_names(HE, JOHN, model))

    def test_application_without_names(self):
        self.assertFalse(have_different_names(JOHN, BILL, Model([SameAsModule()])))
