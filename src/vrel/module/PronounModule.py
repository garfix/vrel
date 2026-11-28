from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.Relation import Parameter, Relation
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
                "unambiguous_pronoun",
                parameters=[Parameter("entity", Id), Parameter("feature", str)],
                query_function=self.unambiguous_pronoun,
            )
        )

        self.add_relation(
            Relation(
                "resolve_anaphora",
                parameters=[Parameter("atoms", list[Atom])],
                query_function=self.resolve_anaphora,
            )
        )

    # ('unambiguous_pronoun', entity, features)
    def unambiguous_pronoun(self, arguments: list, context: ExecutionContext) -> list[list]:

        id, feature_atoms = arguments

        features = {atom.arguments[1]: atom.arguments[2] for atom in feature_atoms}

        ok = self.anaphora_resolver.check_pronoun(id, features, context.model.get_dialog_context())

        if ok:
            return [[None, None]]
        else:
            return []

    def resolve_anaphora(self, arguments: list, context: ExecutionContext) -> list[list]:

        atoms = arguments[0]

        self.anaphora_resolver.resolve_anaphora(
            atoms,
            context.model.get_current_request().semantic_sentence.dialog_parse_tree,
            context.model.get_dialog_context(),
            context.model,
            context.solver,
            context.logger,
        )
        return [[None]]
