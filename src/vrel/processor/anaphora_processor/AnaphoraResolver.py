from vrel.core.constants import SAME_AS
from vrel.core.functions.variables import reify_variable
from vrel.entity.Atom import Atom
from vrel.entity.Clause import Clause
from vrel.entity.DialogContext import DialogContext
from vrel.entity.Id import Id
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.Variable import Variable
from vrel.interface.SomeModel import SomeModel
from vrel.interface.SomeSolver import SomeSolver


class AnaphoraResolver:
    """
    Finds the entities that pronouns refer to.
    The technique is described in docs/techniques/pronouns.md
    """

    def resolve_anaphora(
        self,
        root: ParseTreeNode,
        name_ids: dict[str, Id],
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        same_as_relations = model.find_relations(SAME_AS)
        if len(same_as_relations) == 0:
            return

        dialog_context.consolidate_entities(model)
        dialog_context.start_sentence()

        clause = self.create_clause(root, name_ids)
        self.process_node(root, clause, name_ids, dialog_context, model, solver)

    def create_clause(self, node: ParseTreeNode, name_ids: dict[str, Id]) -> Clause:
        clause = Clause()
        self.add_participants(node, clause, name_ids)
        return clause

    def add_participants(self, node: ParseTreeNode, clause: Clause, name_ids: dict[str, Id]):
        for variable in node.rule.antecedent.implied_syntactic_functions.values():
            clause.add_participant(self.get_entity_id(variable, name_ids))

        for consequent, child in zip(node.rule.consequents, node.children):
            if consequent.is_participant():
                clause.add_participant(self.get_entity_id(consequent.arguments[0], name_ids))

            # a nested clause has its own participants
            if not child.rule.starts_clause():
                self.add_participants(child, clause, name_ids)

    def process_node(
        self,
        node: ParseTreeNode,
        clause: Clause,
        name_ids: dict[str, Id],
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        if isinstance(node.rule.ref, Reference):
            self.resolve_reference(node.rule.ref, clause, dialog_context, model, solver)

        for consequent, child in zip(node.rule.consequents, node.children):
            child_clause = clause
            if child.rule.starts_clause():
                child_clause = self.create_clause(child, name_ids)

            self.process_node(child, child_clause, name_ids, dialog_context, model, solver)

            # the mention is added after the pronouns in the phrase have been resolved
            if consequent.is_participant():
                id = self.get_entity_id(consequent.arguments[0], name_ids)
                dialog_context.add_mention(id, consequent.syntactic_function)

    def get_entity_id(self, variable: str, name_ids: dict[str, Id]) -> Id:
        # a named entity already has an id
        id = name_ids.get(variable)
        return id if id is not None else reify_variable(Variable(variable))

    def resolve_reference(
        self,
        reference: Reference,
        clause: Clause,
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        id = reify_variable(reference.id)

        is_participant = id in clause.participants
        other_participants = self.get_other_participants(clause, [id], is_participant, reference.reflexive)

        referent = dialog_context.find_referent(
            reference.variable, reference.features, other_participants, reference.reflexive, solver
        )

        if referent is not None:
            solver.write_atom(Atom(SAME_AS, id, referent.ids[0]))
            dialog_context.consolidate_entities(model)

    def get_other_participants(self, clause: Clause, ids: list[Id], is_participant: bool, reflexive: bool) -> list[Id]:
        if is_participant:
            return clause.get_other_participants(ids)

        # the pronoun is only a part of a participant
        if reflexive:
            # "a picture of himself": still refers to a participant
            return clause.participants
        else:
            # "his car": can be anyone
            return []

    def check_pronoun(
        self,
        id: Id,
        variable: Variable,
        features: list[Atom],
        reflexive: bool,
        dialog_context: DialogContext,
        solver: SomeSolver,
    ) -> bool:
        """
        A pronoun can be used for an entity only if the reader would resolve it to that same entity.
        """
        ids = dialog_context.get_ids(id)

        is_participant = dialog_context.output_participant in ids
        other_participants = self.get_other_participants(
            dialog_context.output_clause, ids, is_participant, reflexive
        )

        referent = dialog_context.find_referent(variable, features, other_participants, reflexive, solver)

        return referent is not None and id in referent.ids
