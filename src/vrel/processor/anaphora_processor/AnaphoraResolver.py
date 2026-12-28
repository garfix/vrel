from vrel.core.constants import SAME_AS
from vrel.core.functions.terms import bind_variables, get_variables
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
from vrel.module.transform.query import make_query
from vrel.processor.semantic_executor.helper.resolve_names import remove_names_from_list


class AnaphoraResolver:
    """
    Finds the entities that pronouns and definite descriptions refer to.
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
        for consequent, child in zip(node.rule.consequents, node.children):
            child_clause = clause
            if child.rule.starts_clause():
                child_clause = self.create_clause(child, name_ids)

            self.process_node(child, child_clause, name_ids, dialog_context, model, solver)

            # the mention is added after the references in the phrase have been resolved
            if consequent.is_participant():
                id = self.get_entity_id(consequent.arguments[0], name_ids)
                dialog_context.add_mention(id, consequent.syntactic_function)

        # "the block in the box": the box is resolved before the block
        if isinstance(node.rule.ref, Reference):
            self.resolve_reference(node, clause, name_ids, dialog_context, model, solver)

    def get_entity_id(self, variable: str, name_ids: dict[str, Id]) -> Id:
        # a named entity already has an id
        id = name_ids.get(variable)
        return id if id is not None else reify_variable(Variable(variable))

    def resolve_reference(
        self,
        node: ParseTreeNode,
        clause: Clause,
        name_ids: dict[str, Id],
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        reference = node.rule.ref
        if reference.id.name in name_ids:
            # a named entity is already known
            return

        id = reify_variable(reference.id)
        description = self.create_description(node, name_ids, model)

        is_participant = id in clause.participants
        other_participants = self.get_other_participants(clause, [id], is_participant, reference.reflexive)

        entity = dialog_context.find_mentioned_entity(
            reference.id, description, other_participants, reference.reflexive, solver
        )

        referent = None
        if entity is not None:
            referent = entity.ids[0]
        elif not reference.pronoun:
            referent = self.find_known_entity(id, reference.id, description, other_participants, model, solver)

        if referent is not None:
            solver.write_atom(Atom(SAME_AS, id, referent))
            dialog_context.consolidate_entities(model)

    def create_description(self, node: ParseTreeNode, name_ids: dict[str, Id], model: SomeModel) -> list[Atom]:
        """
        The description of the referent is the meaning of the phrase.
        The other entities in it are replaced by their ids, if they are known
        """
        description = remove_names_from_list(make_query(node.sem))

        binding = {}
        for name in get_variables(description):
            if name == node.rule.ref.id.name:
                continue
            id = self.get_entity_id(name, name_ids)
            if name in name_ids or len(model.get_same_as_handler().get_same_as(id)) > 1:
                binding[name] = id

        return bind_variables(description, binding)

    def find_known_entity(
        self,
        id: Id,
        variable: Variable,
        description: list[Atom],
        other_participants: list[Id],
        model: SomeModel,
        solver: SomeSolver,
    ) -> Id | None:
        """
        Finds the only known entity that fits the description. It need not have been mentioned.
        """
        same_as_handler = model.get_same_as_handler()

        # the phrase itself may have been stored already, but it doesn't refer to itself
        excluded = [id] + other_participants

        referent = None
        for result in solver.solve(description):
            candidate = result[variable.name]
            ids = same_as_handler.get_same_as(candidate)

            if referent in ids or self.have_common_id(ids, excluded):
                continue
            if referent is not None:
                # more than one entity: ambiguous
                return None
            referent = candidate

        return referent

    def have_common_id(self, ids1: list[Id], ids2: list[Id]) -> bool:
        for id in ids1:
            if id in ids2:
                return True
        return False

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

        referent = dialog_context.find_mentioned_entity(variable, features, other_participants, reflexive, solver)

        return referent is not None and id in referent.ids
