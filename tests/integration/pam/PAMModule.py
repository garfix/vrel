from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.module.PlainReadWriteModule import PlainReadWriteModule


class PAMModule(PlainReadWriteModule):

    def __init__(self) -> None:
        super().__init__()

        self.add_relation(
            Relation(
                "resolve_name",
                parameters=[Parameter("id", int), Parameter("name", str)],
                query_function=self.resolve_name,
            )
        )

        self.add_relation(
            Relation(
                "name",
                query_function=self.common_query,
                write_function=self.common_write,
                parameters=[Parameter("id", str), Parameter("name", str)],
            )
        )

        self.add_relation(
            Relation(
                "get_into",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "pick_up",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "pull_over",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "to",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "ask",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "person"),
                    Parameter("question", "event"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "tell",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "person"),
                    Parameter("fact", "event"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "stand",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "where",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("fact", "event"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "by",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("object", "object"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "of",
                parameters=[
                    Parameter("id", "thing"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "be",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "hungry",
                parameters=[Parameter("id", "event"), Parameter("subject", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "lost",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "plan",
                parameters=[Parameter("content", "event")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "goal",
                parameters=[Parameter("holder", "person"), Parameter("state", "event")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "side",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "road",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "car",
                parameters=[Parameter("id", "car")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "farmer",
                parameters=[Parameter("id", "farmer")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "she",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "her",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "him",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "he",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "michelin_guide",
                parameters=[Parameter("id", "book")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "want",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "get",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "walk",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "leave",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "give",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                    Parameter("receiver", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "into",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "money",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "gun",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "liquor_store",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "owner",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "walk_over",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "refuse",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "break",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "if",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("condition", "event"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "negated",
                parameters=[Parameter("id", "event")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "for",
                parameters=[
                    Parameter("id", "thing"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "bicycle",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "arm",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "dollars",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "go_through",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "stop",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "take_away",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "take",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "forget",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "remember",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "event"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "have",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "drive_away",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "football_fan",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "cop",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "red_light",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "summons",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "violation",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "speeding",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "license",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "tickets",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "football_game",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "incident",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "watch",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "write",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "fail_course",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "due",
                parameters=[
                    Parameter("id", "thing"),
                    Parameter("time", "str"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "paper",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "civics",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "can_buy",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "buy",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "steal",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "money_for_one",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "stereo",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "television",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "ask_for",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "extension",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "job",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "say",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "event"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "put_on",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "get_out",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "channel",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "ballet",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "lawnmower",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "win",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "cut",
                parameters=[
                    Parameter("id", "event"),
                    Parameter("subject", "person"),
                    Parameter("object", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "race",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "ignition_wire",
                parameters=[
                    Parameter("id", "thing"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        # derived by the plan analyzer
        self.add_relation(
            Relation(
                "conflict",
                parameters=[
                    Parameter("resource", "str"),
                    Parameter("owner", "thing"),
                    Parameter("person1", "person"),
                    Parameter("goal1", "list[Atom]"),
                    Parameter("person2", "person"),
                    Parameter("goal2", "list[Atom]"),
                ],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "treasure",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "dragon",
                parameters=[Parameter("id", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "quiet",
                parameters=[Parameter("id", "event"), Parameter("subject", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "guard",
                parameters=[Parameter("id", "event"), Parameter("subject", "person"), Parameter("object", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "love",
                parameters=[Parameter("id", "event"), Parameter("subject", "person"), Parameter("object", "event")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "drink",
                parameters=[Parameter("id", "event"), Parameter("subject", "person"), Parameter("object", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "hot",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "coffee",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "thermos",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "be_married",
                parameters=[Parameter("id", "event"), Parameter("person1", "person"), Parameter("person2", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "die",
                parameters=[Parameter("id", "event"), Parameter("subject", "person")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "in",
                parameters=[Parameter("id", "event"), Parameter("location", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "accident",
                parameters=[Parameter("id", "thing")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )
        self.add_relation(
            Relation(
                "must",
                parameters=[Parameter("id", "event")],
                query_function=self.common_query,
                write_function=self.common_write,
            )
        )

    def common_write(self, arguments: list, context: ExecutionContext) -> list[list]:
        # print("WRITE", arguments)
        self.insert(context.relation, context.relation.get_parameter_names(), arguments)

    def common_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.select(context.relation, context.relation.get_parameter_names(), arguments)

    def resolve_name(self, arguments: list, context: ExecutionContext) -> list[list]:
        id = arguments[0]
        name = arguments[1]

        name_relation = self.get_relation("name")

        if isinstance(name, str):
            arg_id = Id(name, "person")
            self.insert(name_relation, ["id", "name"], [arg_id, name])
            return [[arg_id, name]]

        out_values = self.select(name_relation, ["id", "name"], [id, name])
        return out_values
