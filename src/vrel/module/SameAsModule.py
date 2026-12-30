from itertools import product
import json
from typing import Set

from vrel.core.constants import E1, E2, SAME_AS
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeSameAsHandler import SomeSameAsHandler
from vrel.module.SqliteMemoryModule import SqliteMemoryModule


class SameAsModule(SomeSameAsHandler, SqliteMemoryModule):

    id_variants: dict

    def __init__(self) -> None:
        super().__init__()

        self.add_relation(
            Relation(
                SAME_AS,
                parameters=[Parameter("id1", None), Parameter("id2", None)],
                query_function=self.read_same_as,
                write_function=self.write_same_as,
            )
        )

    def read_same_as(self, arguments: list, context: ExecutionContext) -> list[list]:
        term1, term2 = arguments

        if isinstance(term1, Variable) and isinstance(term2, Variable):
            return self.get_all_pairs()

        if isinstance(term1, Variable):
            return [[other, None] for other in self.get_other_ids(term2)]

        if isinstance(term2, Variable):
            return [[None, other] for other in self.get_other_ids(term1)]

        if self.same_as(term1, term2):
            return [[None, None]]
        else:
            return []

    # all pairs of different ids that stand for the same entity, in both directions
    def get_all_pairs(self) -> list[list]:
        ids = []
        for pair in self.read_all():
            for id in pair:
                if id not in ids:
                    ids.append(id)

        return [[id, other] for id in ids for other in self.get_other_ids(id)]

    # the other ids that stand for the same entity
    def get_other_ids(self, id: Id) -> list[Id]:
        return [other for other in self.get_same_as(id) if other != id]

    # all pairs of ids that are stored in this module
    def read_all(self) -> list[list]:
        same_as = self.get_relation(SAME_AS)
        results = self.select(same_as, ["id1", "id2"], [E1, E2])

        hydrated = []
        for result in results:
            row = []
            for e in result:
                data = json.loads(e)
                row.append(Id(data["id"], data["type"]))
            hydrated.append(row)

        return hydrated

    def write_same_as(self, arguments: list, context: ExecutionContext):

        dehydrated = [json.dumps({"id": id.id, "type": id.type}) for id in arguments]
        self.write(dehydrated, context)

        # the variants must be determined again
        self.id_variants = None

    def get_same_as_variants(self, bound_arguments: list):

        group = []
        for i, formal in enumerate(bound_arguments):
            if isinstance(bound_arguments[i], Id):
                group.append(self.get_same_as(bound_arguments[i]))
            else:
                group.append([bound_arguments[i]])

        # Carthesian product to produce all combinations that the lists in group allow
        result = [list(t) for t in product(*group)]

        return result

    def get_same_as(self, id: Id) -> list[int | str]:
        if self.id_variants is None:
            self.build_cache()

        if id.type in self.id_variants and str(id.id) in self.id_variants[id.type]:
            return self.id_variants[id.type][str(id.id)]
        else:
            return [id]

    def same_as(self, id1: Id, id2: Id):
        return id2 in self.get_same_as(id1)

    def build_cache(self):
        self.id_variants = {}
        results = self.read_all()

        sets: list[Set] = []
        for result in results:
            id1, id2 = result
            new_sets: list[Set] = []
            combined_set = set([id1, id2])
            for a_set in sets:
                if id1 not in a_set and id2 not in a_set:
                    new_sets.append(a_set)
                else:
                    combined_set.update(a_set)
            new_sets.append(combined_set)
            sets = new_sets

        for a_set in sets:
            for id1 in a_set:
                if not id1.type in self.id_variants:
                    self.id_variants[id1.type] = {}
                if str(id1.id) not in self.id_variants[id1.type]:
                    self.id_variants[id1.type][str(id1.id)] = [id1]
                for id2 in a_set:
                    if id2 == id1:
                        continue
                    self.id_variants[id1.type][str(id1.id)].append(id2)

    def clear(self):
        super().clear()

        self.id_variants = None

        cursor = self.data_source.connection.cursor()

        cursor.execute("CREATE TABLE same_as (entity_type TEXT, id1 TEXT, id2 TEXT)")


class DummySameAsHandler(SomeSameAsHandler):
    def get_same_as(self, id: Id) -> list[Id]:
        return [id]

    def same_as(self, id1: Id, id2: Id) -> bool:
        return id1 == id2

    def get_same_as_variants(self, bound_arguments: list) -> list[list]:
        return [bound_arguments]
