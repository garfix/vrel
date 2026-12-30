from vrel.core.functions.are_equal import are_equal
from .create_records_3v import create_records_3v
from vrel.core.constants import AUTO
from vrel.entity.Atom import Atom
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeDataSource import SomeDataSource
from vrel.interface.SomeModule import SomeModule
from vrel.entity.ExecutionContext import ExecutionContext


class CooperModule(SomeModule):

    def __init__(self, data_source: SomeDataSource) -> None:
        super().__init__()
        self.data_source = data_source
        self.add_relation(
            Relation(
                "resolve_name",
                parameters=[Parameter("id", int), Parameter("name", str)],
                query_function=self.resolve_name,
            )
        )
        self.add_relation(
            Relation(
                "not_3v",
                parameters=[Parameter("atoms", list[Atom]), Parameter("truth_in", str), Parameter("truth_out", str)],
                query_function=self.not_3v,
            )
        )
        self.add_relation(
            Relation(
                "and_3v",
                parameters=[
                    Parameter("atoms_in1", list[Atom]),
                    Parameter("atoms_in1", list[Atom]),
                    Parameter("truth_in1", str),
                    Parameter("truth_in2", str),
                    Parameter("truth_out", str),
                ],
                query_function=self.and_3v,
            )
        )
        self.add_relation(
            Relation(
                "not_equals_3v",
                parameters=[Parameter("op1", any), Parameter("op2", any), Parameter("truth_out", str)],
                query_function=self.not_equals_3v,
            )
        )
        self.add_relation(
            Relation(
                "create_records_3v",
                parameters=[Parameter("atoms", list), Parameter("records", list)],
                query_function=self.create_records_3v,
            )
        )
        self.add_relation(
            Relation(
                "entity",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("name", str)],
            )
        )
        self.add_relation(
            Relation(
                "metal",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "metallic",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "element",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "compound",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "solid",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "gas",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "nonmetal",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "white",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "dark_gray",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "brittle",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "oxide",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "sulfide",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "chloride",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "fuel",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "burns",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "burns_rapidly",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "combustable",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )
        self.add_relation(
            Relation(
                "gasoline",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", "entity"), Parameter("truth", str)],
            )
        )

    def resolve_name(self, arguments: list, context: ExecutionContext) -> list[list]:
        id = arguments[0]
        name = arguments[1].lower()
        entity = self.get_relation("entity")

        out_values = self.select(entity, ["id", "name"], [id, name])
        if len(out_values) > 0:
            return out_values
        else:
            # if id is given, a new name is linked to that id
            if isinstance(id, Variable):
                # otherwise a new id is created for the name
                id = AUTO
            self.insert(
                entity,
                ["id", "name"],
                [id, name],
            )
            out_values = self.select(entity, ["id", "name"], [Variable("Id"), name])
            id = out_values[0][0]

            return [[id, None]]

    # ('not_3v', atoms, truth_in, truth_out)
    def not_3v(self, arguments: list, context: ExecutionContext) -> list[list]:

        atoms, var, _ = arguments

        results = context.solver.solve(atoms)

        if isinstance(var, Variable):
            truth = results[0][var.name] if len(results) > 0 else "unknown"
        else:
            raise Exception("Unhandled case")

        if truth == "true":
            return [[None, None, "false"]]
        elif truth == "false":
            return [[None, None, "true"]]
        else:
            return [[None, None, "unknown"]]

    # ('and_3v', atoms1, atoms2, truth1, truth2, out)
    def and_3v(self, arguments: list, context: ExecutionContext) -> list[list]:
        """
        Performs an and on atoms1 and atoms2.
        todo: currently this only works when all results are the same (it presumes there's one result)
        """

        atoms1, atoms2, var1, var2, _ = arguments

        results = context.solver.solve(atoms1 + atoms2)

        if isinstance(var1, Variable):
            truth1 = results[0][var1.name] if len(results) > 0 else "unknown"
        else:
            raise Exception("Unhandled case")

        if isinstance(var2, Variable):
            truth2 = results[0][var2.name] if len(results) > 0 else "unknown"
        else:
            raise Exception("Unhandled case")

        if truth1 == "true" and truth2 == "false":
            return [[None, None, None, None, "false"]]
        elif truth1 == "true" and truth2 == "unknown":
            return [[None, None, None, None, "unknown"]]
        elif truth1 == "true" and truth2 == "true":
            return [[None, None, None, None, "true"]]

        elif truth1 == "false" and truth2 == "false":
            return [[None, None, None, None, "false"]]
        elif truth1 == "false" and truth2 == "unknown":
            return [[None, None, None, None, "unknown"]]
        elif truth1 == "false" and truth2 == "true":
            return [[None, None, None, None, "false"]]

        elif truth1 == "unknown" and truth2 == "false":
            return [[None, None, None, None, "unknown"]]
        elif truth1 == "unknown" and truth2 == "unknown":
            return [[None, None, None, None, "unknown"]]
        elif truth1 == "unknown" and truth2 == "true":
            return [[None, None, None, None, "unknown"]]

        raise Exception(f"'and_3v' doesn't accept arguments: {arguments}")

    def not_equals_3v(self, arguments: list, context: ExecutionContext) -> list[list]:
        """
        Performs an and on atoms1 and atoms2.
        """

        value1, value2, _ = arguments

        if not are_equal(value1, value2, self.same_as_handler):
            return [[None, None, "true"]]
        else:
            return [[None, None, "false"]]

    def create_records_3v(self, arguments: list, context: ExecutionContext) -> list[list]:
        atoms = arguments[0]
        result = create_records_3v(atoms)
        return [[None, result]]

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        results = self.select(context.relation, context.relation.get_parameter_names(), arguments)
        if len(results) > 0:
            return results
        else:
            return []

    def common_write(self, arguments: list, context: ExecutionContext) -> list[list]:
        self.insert(context.relation, context.relation.get_parameter_names(), arguments)
