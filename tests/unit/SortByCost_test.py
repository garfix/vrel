import unittest

from vrel.core.Model import Model
from vrel.core.Solver import Solver
from vrel.core.constants import E1, E2, LARGE, MEDIUM
from vrel.entity.Atom import Atom
from vrel.entity.Relation import Parameter, Relation
from vrel.interface.SomeModule import SomeModule
from vrel.module.optimizer.SortByCost import SortByCost


class TestSortByCost(unittest.TestCase):

    def test_sizes(self):
        """
        An argument without a size doesn't reduce the cost, and a relation without a size comes last
        """
        module = SomeModule()
        module.add_relation(Relation("greater", [Parameter("a", int), Parameter("b", int)]))
        module.add_relation(Relation("name", [Parameter("id", str), Parameter("name", str)], relation_size=LARGE))
        module.add_relation(Relation("country", [Parameter("id", str, MEDIUM)], relation_size=MEDIUM))
        model = Model([module])

        greater, name, country = Atom("greater", E1, E2), Atom("name", E1, "chad"), Atom("country", E1)
        result = SortByCost().sort([greater, name, country], Solver(model), model)

        self.assertEqual(result, [country, name, greater])
