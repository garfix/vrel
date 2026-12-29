from vrel.core.functions.terms import bind_variables
from vrel.entity.Atom import Atom
from vrel.entity.Clause import Clause
from vrel.entity.DialogEntity import DialogEntity
from vrel.entity.Id import Id
from vrel.entity.Mention import Mention
from vrel.entity.Variable import Variable
from vrel.interface.SomeSolver import SomeSolver


class DialogContext:
    """
    Keeps track of the entities that are mentioned in the dialog.
    The technique is described in docs/techniques/pronouns.md
    """

    sentence_number: int
    entities: list[DialogEntity]
    # variable => description, for the entities that are introduced by the current sentence, and not known
    descriptions: dict[str, list[Atom]]
    # the clause that is currently generated
    output_clause: Clause
    # the participant that is currently generated
    output_participant: Id | None

    def __init__(self):
        self.sentence_number = 0
        self.entities = []
        self.descriptions = {}
        self.output_clause = Clause()
        self.output_participant = None

    def copy(self) -> "DialogContext":
        """
        A copy to try out a reading of a sentence
        """
        dialog_context = DialogContext()
        dialog_context.sentence_number = self.sentence_number
        dialog_context.entities = [DialogEntity([*entity.ids], [*entity.mentions]) for entity in self.entities]
        dialog_context.descriptions = {**self.descriptions}
        return dialog_context

    def start_sentence(self):
        """
        Starts a sentence of the user or the system. A sentence without mentions ("OK") doesn't count
        """
        self.descriptions = {}

        if self.has_mentions(self.sentence_number):
            self.sentence_number += 1

    def has_mentions(self, sentence_number: int) -> bool:
        for entity in self.entities:
            for mention in entity.mentions:
                if mention.sentence_number == sentence_number:
                    return True
        return False

    def start_output_sentence(self):
        self.start_sentence()
        self.output_clause = Clause()
        self.output_participant = None

    def add_mention(self, id: Id, syntactic_function: str):
        entity = self.find_entity(id)
        if entity is None:
            entity = DialogEntity([id], [])
            self.entities.append(entity)

        entity.add_mention(Mention(self.sentence_number, syntactic_function))

    def find_entity(self, id: Id) -> DialogEntity | None:
        for entity in self.entities:
            if id in entity.ids:
                return entity
        return None

    def get_ids(self, id: Id) -> list[Id]:
        """
        Returns all ids of the entity that is known by `id`
        """
        entity = self.find_entity(id)
        return [id] if entity is None else entity.ids

    def identify(self, id: Id, referent_ids: list[Id]):
        """
        The phrase that is known by `id` refers to the entity that is known by `referent_ids`
        """
        entity = self.find_entity(referent_ids[0])
        if entity is None:
            entity = DialogEntity([*referent_ids], [])
            self.entities.append(entity)

        if id not in entity.ids:
            entity.ids.append(id)

    def consolidate_entities(self, model):
        """
        Merges entities whose ids are same_as.
        """
        same_as_handler = model.get_same_as_handler()

        old_entities = self.entities
        self.entities = []
        for old_entity in old_entities:
            entity = self.find_entity(old_entity.ids[0])
            if entity is None:
                ids = same_as_handler.get_same_as(old_entity.ids[0])
                self.entities.append(DialogEntity(ids, old_entity.mentions))
            else:
                for mention in old_entity.mentions:
                    entity.add_mention(mention)

    def find_mentioned_entities(
        self,
        variable: Variable,
        features: list[Atom],
        other_participants: list[Id],
        reflexive: bool,
        solver: SomeSolver,
    ) -> list[DialogEntity]:
        """
        Finds the entities that have the features (atoms about `variable`), the most salient one first.
        A reflexive pronoun refers to one of the other participants in its clause, any other phrase does not.
        """
        candidates = []

        for entity in self.entities:
            if entity.get_saliency(self.sentence_number) == 0:
                continue
            if self.is_one_of(entity, other_participants) != reflexive:
                continue
            if not self.has_features(entity, variable, features, solver):
                continue
            candidates.append(entity)

        candidates.sort(key=lambda entity: entity.get_saliency(self.sentence_number), reverse=True)
        return candidates

    def find_most_salient(self, entities: list[DialogEntity], first_sentence: int = 0) -> list[DialogEntity]:
        """
        If several entities are equally salient, it returns them all.
        Only the mentions since `first_sentence` count.
        """
        most_salient = []
        highest = 0
        for entity in entities:
            saliency = entity.get_saliency(self.sentence_number, first_sentence)
            if saliency > highest:
                most_salient = []
                highest = saliency
            if saliency == highest:
                most_salient.append(entity)
        return most_salient

    def find_most_salient_in_answer(self, entities: list[DialogEntity]) -> list[DialogEntity]:
        """
        An answer continues its question, so only the mentions in these two sentences count.
        If none of the entities is mentioned there, the whole dialog counts.
        """
        question = self.sentence_number - 1

        for entity in entities:
            if entity.get_saliency(self.sentence_number, question) > 0:
                return self.find_most_salient(entities, question)

        return self.find_most_salient(entities)

    def is_one_of(self, entity: DialogEntity, ids: list[Id]) -> bool:
        for id in ids:
            if id in entity.ids:
                return True
        return False

    def has_features(self, entity: DialogEntity, variable: Variable, features: list[Atom], solver: SomeSolver) -> bool:
        bound_features = bind_variables(features, {variable.name: entity.ids[0]})
        if len(solver.solve(bound_features)) > 0:
            return True

        for id in entity.ids:
            if id.id in self.descriptions:
                return self.implies_features(id.id, self.descriptions[id.id], variable, features, solver)

        return False

    def implies_features(
        self, described: str, description: list[Atom], variable: Variable, features: list[Atom], solver: SomeSolver
    ) -> bool:
        """
        An entity that is only described ("a block") has the features if all known entities with that description do
        """
        results = solver.solve(description)
        for result in results:
            if len(solver.solve(bind_variables(features, {variable.name: result[described]}))) == 0:
                return False

        return len(results) > 0
