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
    # the clause that is currently generated
    output_clause: Clause
    # the participant that is currently generated
    output_participant: Id | None

    def __init__(self):
        self.sentence_number = 0
        self.entities = []
        self.output_clause = Clause()
        self.output_participant = None

    def start_sentence(self):
        self.sentence_number += 1

    def start_output_sentence(self):
        self.start_sentence()
        self.output_clause = Clause()
        self.output_participant = None

    def end_output_sentence(self):
        """
        The mentions in an output sentence count only while that sentence is being generated
        """
        entities = []
        for entity in self.entities:
            entity.remove_mentions(self.sentence_number)
            if len(entity.mentions) > 0:
                entities.append(entity)

        self.entities = entities
        self.sentence_number -= 1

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

    def find_referent(
        self,
        variable: Variable,
        features: list[Atom],
        other_participants: list[Id],
        reflexive: bool,
        solver: SomeSolver,
    ) -> DialogEntity | None:
        """
        Finds the entity that a pronoun refers to: the single most salient entity that has the features
        (atoms about `variable`). A reflexive pronoun refers to one of the other participants in its clause,
        any other pronoun does not.
        """
        referent = None
        highest_saliency = 0

        for entity in self.entities:
            saliency = entity.get_saliency(self.sentence_number)
            if saliency == 0 or saliency < highest_saliency:
                continue
            if self.is_one_of(entity, other_participants) != reflexive:
                continue
            if not self.has_features(entity, variable, features, solver):
                continue

            if saliency == highest_saliency:
                # equally salient: ambiguous, unless an even more salient entity is found
                referent = None
            else:
                referent = entity
                highest_saliency = saliency

        return referent

    def is_one_of(self, entity: DialogEntity, ids: list[Id]) -> bool:
        for id in ids:
            if id in entity.ids:
                return True
        return False

    def has_features(self, entity: DialogEntity, variable: Variable, features: list[Atom], solver: SomeSolver) -> bool:
        bound_features = bind_variables(features, {variable.name: entity.ids[0]})
        return len(solver.solve(bound_features)) > 0
