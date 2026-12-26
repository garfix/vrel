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
                "resolve_anaphora",
                parameters=[Parameter("atoms", list[Atom])],
                query_function=self.resolve_anaphora,
            )
        )

    # ('resolve_anaphora', atoms)
    def resolve_anaphora(self, arguments: list, context: ExecutionContext) -> list[list]:

        atoms = arguments[0]

        request = context.model.get_current_request()

        self.anaphora_resolver.resolve_anaphora(
            atoms,
            request.semantic_sentence.dialog_parse_tree,
            request.name_ids,
            context.model.get_dialog_context(),
            context.model,
            context.solver,
            context.logger,
        )
        return [[None]]

    # ('check_pronoun', entity, variable, [feature-atoms])
    def check_pronoun(self, arguments: list, context: ExecutionContext) -> list[list]:

        id, variable, features = arguments

        ok = self.anaphora_resolver.check_pronoun(
            id, variable, features, context.model.get_dialog_context(), context.solver
        )

        if ok:
            return [[None, None, None]]
        else:
            return []
