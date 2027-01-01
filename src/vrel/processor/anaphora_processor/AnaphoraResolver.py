from vrel.core.constants import SAME_AS
from vrel.core.functions.terms import bind_variables, get_variables
from vrel.core.functions.variables import REIFIED_TYPE, reify, reify_variable
from vrel.entity.Atom import Atom
from vrel.entity.Clause import Clause
from vrel.entity.DialogContext import DialogContext
from vrel.entity.DialogEntity import DialogEntity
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
        references = SentenceReferences(name_ids, get_variables(make_query(semantics)), [])

        clause = self.create_clause(root, references)
        self.process_node(root, clause, None, references, dialog_context, model, solver)
        solver.solve([Atom("store", references.identities)])

        return bind_variables(semantics, references.substitution), references.unresolved

    def find_readings(
        self,
        root: ParseTreeNode,
        semantics: list[Atom],
        name_ids: dict[str, Id],
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ) -> list[Atom]:
        """
        Returns all readings of a sentence in a story: reading(atoms, identities), the most salient one first.
        The identities must be stored for the reading that is chosen.
        """
        same_as_relations = model.find_relations(SAME_AS)
        if len(same_as_relations) == 0:
            return [Atom("reading", reify(semantics), [])]

        dialog_context.consolidate_entities(model)
        dialog_context.start_sentence()

        readings = []
        choices = []
        while choices is not None:
            # the entities in a story are not variables, but new entities
            references = SentenceReferences(name_ids, [], choices)
            clause = self.create_clause(root, references)
            self.process_node(root, clause, None, references, dialog_context.copy(), model, solver)

            atoms = reify(bind_variables(semantics, references.substitution))
            readings.append(Atom("reading", atoms, references.identities))
            choices = self.get_next_choices(references)

        # these are the same for all readings
        self.add_mentions(root, SentenceReferences(name_ids, [], []), dialog_context)

        return readings

    def get_next_choices(self, references: SentenceReferences) -> list[int] | None:
        """
        Moves the last reference that has more options to its next option. The references after it start again.
        None: all combinations have been tried
        """
        option_counts = references.option_counts
        choices = references.choices + [0] * (len(option_counts) - len(references.choices))

        for i in reversed(range(len(choices))):
            if choices[i] + 1 < option_counts[i]:
                return choices[:i] + [choices[i] + 1]

        return None

    def add_mentions(self, node: ParseTreeNode, references: SentenceReferences, dialog_context: DialogContext):
        for consequent, child in zip(node.rule.consequents, node.children):
            self.add_mentions(child, references, dialog_context)
            if consequent.is_participant():
                id = self.get_entity_id(consequent.arguments[0], references)
                dialog_context.add_mention(id, consequent.syntactic_function)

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
        phrase: ParseTreeNode | None,
        references: SentenceReferences,
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ):
        # phrase: the innermost description that the child is a part of
        is_reference = isinstance(node.rule.ref, Reference)
        child_phrase = node if is_reference and not node.rule.ref.pronoun else phrase

        for consequent, child in zip(node.rule.consequents, node.children):
            child_clause = clause
            if child.rule.starts_clause():
                child_clause = self.create_clause(child, references)

            self.process_node(child, child_clause, child_phrase, references, dialog_context, model, solver)

            # the mention is added after the references in the phrase have been resolved
            if consequent.is_participant():
                id = self.get_entity_id(consequent.arguments[0], references)
                dialog_context.add_mention(id, consequent.syntactic_function)
                self.add_description(consequent.arguments[0], child, references, dialog_context)

        # "the block in the box": the box is resolved before the block
        if is_reference:
            self.resolve_reference(node, clause, phrase, references, dialog_context, model, solver)

    def get_entity_id(self, variable: str, references: SentenceReferences) -> Id:
        # a named entity already has an id
        id = references.name_ids.get(variable)
        return id if id is not None else reify_variable(Variable(variable))

    def resolve_reference(
        self,
        node: ParseTreeNode,
        clause: Clause,
        phrase: ParseTreeNode | None,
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

        entities = dialog_context.find_mentioned_entities(
            reference.id, description, other_participants, reference.reflexive, solver
        )
        # "his bicycle": prefer the persons that are known to have a bicycle
        fitting = []
        if reference.pronoun and phrase is not None:
            fitting = self.find_fitting_entities(entities, reference.id, phrase, references, dialog_context, solver)
            entities = fitting + [entity for entity in entities if entity not in fitting]

        candidates = [entity.ids[0] for entity in entities]
        most_salient = [entity.ids[0] for entity in dialog_context.find_most_salient(fitting or entities)]

        if len(candidates) == 0 and not reference.pronoun:
            candidates = self.find_known_entities(
                id, reference.id, description, other_participants, dialog_context, model, solver
            )
            most_salient = candidates

        candidates = self.choose_candidates(most_salient, candidates, references)

        substitutes = []
        for candidate in candidates:
            ids = self.get_all_ids(candidate, dialog_context, model)
            substitutes.append(self.get_substitute(id, ids, references))

        if len(candidates) == 1:
            references.identities.append(Atom(SAME_AS, id, candidates[0]))
            dialog_context.identify(id, self.get_all_ids(candidates[0], dialog_context, model))

        if len(substitutes) == 1:
            references.substitution[reference.id.name] = substitutes[0]
        else:
            references.unresolved.append(Atom("unresolved", node.get_text(), substitutes))

    def find_fitting_entities(
        self,
        entities: list[DialogEntity],
        variable: Variable,
        phrase: ParseTreeNode,
        references: SentenceReferences,
        dialog_context: DialogContext,
        solver: SomeSolver,
    ) -> list[DialogEntity]:
        """
        Finds the entities for which the whole phrase, that contains the pronoun, describes something that is known
        """
        description = self.create_description(phrase.sem, phrase.rule.ref.id.name, references)

        fitting = []
        for entity in entities:
            if dialog_context.has_features(entity, variable, description, solver):
                fitting.append(entity)
        return fitting

    def choose_candidates(
        self, most_salient: list[Id], candidates: list[Id], references: SentenceReferences
    ) -> list[Id]:
        """
        The first option is the most salient candidate; if there are several, or none, the reference is unresolved.
        The next options are the other candidates.
        """
        options = [most_salient]
        for candidate in candidates:
            if [candidate] != most_salient:
                options.append([candidate])

        index = len(references.option_counts)
        references.option_counts.append(len(options))

        choice = references.choices[index] if index < len(references.choices) else 0
        return options[choice]

    def get_all_ids(self, id: Id, dialog_context: DialogContext, model: SomeModel) -> list[Id]:
        if dialog_context.find_entity(id) is not None:
            return dialog_context.get_ids(id)
        return model.get_same_as_handler().get_same_as(id)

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
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
    ) -> list[Id]:
        """
        Finds the known entities that fit the description. They need not have been mentioned.
        """
        # the phrase itself may have been stored already, but it doesn't refer to itself
        excluded = [id] + other_participants

        candidates = []
        for result in solver.solve(description):
            candidate = result[variable.name]
            ids = self.get_all_ids(candidate, dialog_context, model)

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

        id: the entity that the writer means
        variable: stands for the entity that the reader looks for; each candidate is tried in its place
        features: what the pronoun tells the reader about `variable`, for example: male(E2)
        """
        ids = dialog_context.get_ids(id)

        is_participant = dialog_context.output_participant in ids
        other_participants = self.get_other_participants(
            dialog_context.output_clause, ids, is_participant, reflexive
        )

        # an answer continues its question, so only the mentions in these two sentences count
        question = dialog_context.sentence_number - 1
        entities = dialog_context.find_mentioned_entities(
            variable, features, other_participants, reflexive, solver, question
        )
        candidates = dialog_context.find_most_salient(entities, question)

        return len(candidates) == 1 and id in candidates[0].ids
