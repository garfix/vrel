from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Relation import Parameter, Relation
from vrel.module.PlainReadWriteModule import PlainReadWriteModule


class KitchenModule(PlainReadWriteModule):
    """
    The state of the kitchen
    """

    def __init__(self) -> None:
        super().__init__()

        self.add_relation(
            Relation(
                "at",
                parameters=[Parameter("thing", str), Parameter("place", str)],
                query_function=self.common_query,
                write_function=self.common_write,
                remove_function=self.common_remove,
            )
        )
        self.add_relation(
            Relation(
                "dirty",
                parameters=[Parameter("thing", str)],
                query_function=self.common_query,
                write_function=self.common_write,
                remove_function=self.common_remove,
            )
        )

        self.add_atom(Atom("at", "fork", "counter"))
        self.add_atom(Atom("at", "spoon", "drawer"))
        self.add_atom(Atom("at", "knife", "drawer"))
        self.add_atom(Atom("at", "bowl", "cupboard"))

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.query(context.relation, arguments)

    def common_write(self, arguments: list, context: ExecutionContext):
        self.add_atom(Atom(context.relation.predicate, *arguments))

    def common_remove(self, arguments: list, context: ExecutionContext):
        self.remove_atom(Atom(context.relation.predicate, *arguments))
