from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeModule import SomeModule
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.processor.anaphora_processor.AnaphoraResolver import AnaphoraResolver


class PronounModule(SomeModule):
    """
    This module checks if a pronoun is suitable for generation.
    """

    anaphora_resolver: AnaphoraResolver

    def __init__(self):

        super().__init__()

        self.anaphora_resolver = AnaphoraResolver()

        self.add_relation(
            Relation(
                "check_pronoun",
                parameters=[
                    Parameter("entity", Id),
                    Parameter("variable", Variable),
                    Parameter("features", list[Atom]),
                ],
                query_function=self.check_pronoun,
            )
        )

        self.add_relation(
            Relation(
                "check_reflexive_pronoun",
                parameters=[
                    Parameter("entity", Id),
                    Parameter("variable", Variable),
                    Parameter("features", list[Atom]),
                ],
                query_function=self.check_reflexive_pronoun,
            )
        )

        self.add_relation(
            Relation(
                "resolve_anaphora",
                parameters=[
                    Parameter("in", list[Atom]),
                    Parameter("out", list[Atom]),
                    Parameter("unresolved", list[Atom]),
                ],
                query_function=self.resolve_anaphora,
            )
        )

        self.add_relation(
            Relation(
                "find_readings",
                parameters=[
                    Parameter("in", list[Atom]),
                    Parameter("readings", list[Atom]),
                ],
                query_function=self.find_readings,
            )
        )

    # ('find_readings', atoms, result-variable)
    def find_readings(self, arguments: list, context: ExecutionContext) -> list[list]:

        request = context.model.get_current_request()

        readings = self.anaphora_resolver.find_readings(
            request.semantic_sentence.dialog_parse_tree,
            arguments[0],
            request.name_ids,
            context.model.get_dialog_context(),
            context.model,
            context.solver,
        )
        return [[None, readings]]

    # ('resolve_anaphora', atoms, result-variable, unresolved-variable)
    def resolve_anaphora(self, arguments: list, context: ExecutionContext) -> list[list]:

        request = context.model.get_current_request()

        resolved, unresolved = self.anaphora_resolver.resolve_anaphora(
            request.semantic_sentence.dialog_parse_tree,
            arguments[0],
            request.name_ids,
            context.model.get_dialog_context(),
            context.model,
            context.solver,
        )
        return [[None, resolved, unresolved]]

    # ('check_pronoun', entity, variable, [feature-atoms])
    def check_pronoun(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.check(arguments, False, context)

    # ('check_reflexive_pronoun', entity, variable, [feature-atoms])
    def check_reflexive_pronoun(self, arguments: list, context: ExecutionContext) -> list[list]:
        return self.check(arguments, True, context)

    def check(self, arguments: list, reflexive: bool, context: ExecutionContext) -> list[list]:

        id, variable, features = arguments

        # the intent may have stored new identities
        context.model.get_dialog_context().consolidate_entities(context.model)

        ok = self.anaphora_resolver.check_pronoun(
            id, variable, features, reflexive, context.model.get_dialog_context(), context.solver
        )

        if ok:
            return [[None, None, None]]
        else:
            return []
