from vrel.core.constants import SAME_AS
from vrel.core.functions.terms import bind_variables, get_variables
from vrel.core.functions.variables import REIFIED_TYPE, reify_variable
from vrel.entity.Atom import Atom
from vrel.entity.Clause import Clause
from vrel.entity.DialogContext import DialogContext
from vrel.entity.Id import Id
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.SentenceReferences import SentenceReferences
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
        semantics: list[Atom],
        name_ids: dict[str, Id],
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ) -> tuple[list[Atom], list[Atom]]:
        """
        Returns the semantics, in which the variables of the references have been replaced by their referents,
        and the references that could not be resolved: unresolved(phrase, candidates)
        """
        same_as_relations = model.find_relations(SAME_AS)
        if len(same_as_relations) == 0:
            return semantics, []

        dialog_context.consolidate_entities(model)
        dialog_context.start_sentence()

        # reified semantics, of a story, has no variables
        references = SentenceReferences(name_ids, get_variables(make_query(semantics)))

        clause = self.create_clause(root, references)
        self.process_node(root, clause, references, dialog_context, model, solver)

        return bind_variables(semantics, references.substitution), references.unresolved

    def create_clause(self, node: ParseTreeNode, references: SentenceReferences) -> Clause:
        clause = Clause()
        self.add_participants(node, clause, references)
        return clause

    def add_participants(self, node: ParseTreeNode, clause: Clause, references: SentenceReferences):
        for variable in node.rule.antecedent.implied_syntactic_functions.values():
            clause.add_participant(self.get_entity_id(variable, references))

        for consequent, child in zip(node.rule.consequents, node.children):
            if consequent.is_participant():
                clause.add_participant(self.get_entity_id(consequent.arguments[0], references))

            # a nested clause has its own participants
            if not child.rule.starts_clause():
                self.add_participants(child, clause, references)

    def process_node(
        self,
        node: ParseTreeNode,
        clause: Clause,
        references: SentenceReferences,
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        for consequent, child in zip(node.rule.consequents, node.children):
            child_clause = clause
            if child.rule.starts_clause():
                child_clause = self.create_clause(child, references)

            self.process_node(child, child_clause, references, dialog_context, model, solver)

            # the mention is added after the references in the phrase have been resolved
            if consequent.is_participant():
                id = self.get_entity_id(consequent.arguments[0], references)
                dialog_context.add_mention(id, consequent.syntactic_function)
                self.add_description(consequent.arguments[0], child, references, dialog_context)

        # "the block in the box": the box is resolved before the block
        if isinstance(node.rule.ref, Reference):
            self.resolve_reference(node, clause, references, dialog_context, model, solver)

    def get_entity_id(self, variable: str, references: SentenceReferences) -> Id:
        # a named entity already has an id
        id = references.name_ids.get(variable)
        return id if id is not None else reify_variable(Variable(variable))

    def resolve_reference(
        self,
        node: ParseTreeNode,
        clause: Clause,
        references: SentenceReferences,
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        reference = node.rule.ref
        if reference.id.name in references.name_ids:
            # a named entity is already known
            return

        id = reify_variable(reference.id)
        description = self.create_description(node.sem, reference.id.name, references)

        if self.depends_on_sentence(description, references):
            # "the thing that supports it": known only when the sentence is executed
            return

        is_participant = id in clause.participants
        other_participants = self.get_other_participants(clause, [id], is_participant, reference.reflexive)

        candidates = []
        for entity in dialog_context.find_mentioned_entities(
            reference.id, description, other_participants, reference.reflexive, solver
        ):
            candidates.append(entity.ids[0])

        if len(candidates) == 0 and not reference.pronoun:
            candidates = self.find_known_entities(id, reference.id, description, other_participants, model, solver)

        if len(candidates) == 1:
            solver.write_atom(Atom(SAME_AS, id, candidates[0]))
            dialog_context.consolidate_entities(model)

        same_as_handler = model.get_same_as_handler()
        substitutes = []
        for candidate in candidates:
            substitutes.append(self.get_substitute(id, same_as_handler.get_same_as(candidate), references))

        if len(substitutes) == 1:
            references.substitution[reference.id.name] = substitutes[0]
        else:
            references.unresolved.append(Atom("unresolved", node.get_text(), substitutes))

    def get_substitute(self, id: Id, ids: list[Id], references: SentenceReferences) -> Id | Variable:
        """
        Finds the best replacement for the variable of a reference, given all ids of the referent
        """
        # an entity of the domain
        for other_id in ids:
            if other_id.type != REIFIED_TYPE:
                return other_id

        # an entity in the same sentence: only its variable is known
        for other_id in ids:
            if other_id != id and other_id.id in references.free_variables:
                if other_id.id not in references.substitution:
                    return Variable(other_id.id)

        # an entity that was introduced by an earlier sentence
        for other_id in ids:
            if other_id != id:
                return other_id

        return id

    def add_description(
        self, variable: str, node: ParseTreeNode, references: SentenceReferences, dialog_context: DialogContext
    ):
        """
        An entity that is introduced by a question or command is not known; there's only the phrase that describes it
        """
        if variable not in references.free_variables or variable in references.substitution:
            return

        # the meaning of a phrase can also be a value, like a number
        if not isinstance(node.sem, (Atom, list)):
            return

        description = self.create_description(node.sem, variable, references)
        if variable in get_variables(description):
            dialog_context.descriptions[variable] = description

    def depends_on_sentence(self, description: list[Atom], references: SentenceReferences) -> bool:
        """
        Does the description contain a reference to another entity in the same sentence?
        """
        variables = get_variables(description)
        for referent in references.substitution.values():
            if isinstance(referent, Variable) and referent.name in variables:
                return True
        return False

    def create_description(self, semantics: any, variable: str, references: SentenceReferences) -> list[Atom]:
        """
        The description of an entity is the meaning of the phrase.
        The other entities in it are replaced by their referents, if these are known
        """
        description = remove_names_from_list(make_query([semantics]))

        binding = references.name_ids | references.substitution
        binding.pop(variable, None)

        return bind_variables(description, binding)

    def find_known_entities(
        self,
        id: Id,
        variable: Variable,
        description: list[Atom],
        other_participants: list[Id],
        model: SomeModel,
        solver: SomeSolver,
    ) -> list[Id]:
        """
        Finds the known entities that fit the description. They need not have been mentioned.
        """
        same_as_handler = model.get_same_as_handler()

        # the phrase itself may have been stored already, but it doesn't refer to itself
        excluded = [id] + other_participants

        candidates = []
        for result in solver.solve(description):
            candidate = result[variable.name]
            ids = same_as_handler.get_same_as(candidate)

            # the same entity may be found more than once
            if not self.have_common_id(ids, excluded + candidates):
                candidates.append(candidate)

        return candidates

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

        candidates = dialog_context.find_mentioned_entities(variable, features, other_participants, reflexive, solver)

        return len(candidates) == 1 and id in candidates[0].ids
