from itertools import product
import json
from typing import Set

from vrel.core.Logger import Logger
from vrel.core.constants import E1, E2, SAME_AS
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeModel import SomeModel
from vrel.interface.SomeSameAsHandler import SomeSameAsHandler
from vrel.module.SqliteMemoryModule import SqliteMemoryModule


class SameAsModule(SomeSameAsHandler, SqliteMemoryModule):

    model: SomeModel
    id_variants: dict

    def __init__(self) -> None:
        super().__init__()

        self.id_variants = None

        self.add_relation(
            Relation(
                SAME_AS,
                parameters=[Parameter("id1", None), Parameter("id2", None)],
                query_function=self.same_as_read,
                write_function=self.same_as_write,
            )
        )

    def same_as_read(self, arguments: list, context: ExecutionContext) -> list[list]:
        term1, term2 = arguments

        if isinstance(term1, Variable) and isinstance(term2, Variable):
            same_as = self.get_relation(SAME_AS)
            results = self.select(same_as, ["id1", "id2"], [term1, term2])

            hydrated = []
            for result in results:
                row = []
                for e in result:
                    data = json.loads(e)
                    row.append(Id(data["id"], data["type"]))
                hydrated.append(row)

            return hydrated

        handler = context.model.get_same_as_handler()
        if handler and handler.same_as(term1, term2):
            return [[None, None]]
        else:
            return []

    def same_as_write(self, arguments: list, context: ExecutionContext) -> list[list]:

        dehydrated = [json.dumps({"id": id.id, "type": id.type}) for id in arguments]
        return self.write(dehydrated, context)

    def get_same_as_variants(self, bound_arguments: list, relation: Relation):

        group = []
        for i, formal in enumerate(bound_arguments):
            # print(relation.predicate)
            if isinstance(bound_arguments[i], Id):
                group.append(self.get_same_as(bound_arguments[i]))
            else:
                group.append([bound_arguments[i]])

        # Carthesian product to produce all combinations that the lists in group allow
        result = [list(t) for t in product(*group)]

        return result

    def clear_cache(self):
        self.id_variants = None

    def get_same_as(self, id: Id) -> list[int | str]:
        if self.id_variants is None:
            self.build_cache()

        # print("variants", self.id_variants)

        if id.type in self.id_variants and str(id.id) in self.id_variants[id.type]:
            return self.id_variants[id.type][str(id.id)]
        else:
            return [id]

    def same_as(self, id1: Id, id2: Id):
        return id2 in self.get_same_as(id1)

    def build_cache(self):
        relations = self.model.find_relations(SAME_AS)
        if len(relations) == 0:
            return [id]

        self.id_variants = {}

        relation = relations[0]
        context = ExecutionContext(relation, None, self.model, Logger())
        results = relation.query_function([E1, E2], context)

        # print("** RESULTS", results)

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

        # print("** SETS", sets)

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

        # print("** VARIANTS", self.id_variants)

    def clear(self):
        super().clear()

        cursor = self.data_source.connection.cursor()

        cursor.execute("CREATE TABLE same_as (entity_type TEXT, id1 TEXT, id2 TEXT)")


class DummySameAsHandler(SomeSameAsHandler):
    def get_same_as(self, id: Id) -> list[Id]:
        return [id]

    def same_as(self, id1: Id, id2: Id) -> bool:
        return id1 == id2

    def get_same_as_variants(self, bound_arguments: list, relation: Relation) -> list[list]:
        return [bound_arguments]

    def clear_cache(self):
        return
