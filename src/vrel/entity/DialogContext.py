from vrel.core.constants import SEM_FUNCTION_INDIRECT_OBJECT, SEM_FUNCTION_OBJECT, SEM_FUNCTION_SUBJECT
from vrel.entity.Atom import Atom
from vrel.entity.DialogEntity import DialogEntity
from vrel.entity.Id import Id

DECAY = 0.5
THRESHOLD = 0.125

# 0 = subject, 1 = object, 2 = indirect object
score = {SEM_FUNCTION_SUBJECT: 3, SEM_FUNCTION_OBJECT: 2, SEM_FUNCTION_INDIRECT_OBJECT: 1}


class DialogContext:
    entities: list[DialogEntity]

    def __init__(self):
        self.entities = []

    def consolidate_entities(self, model):
        """
        Merges entities whose ids are same_as.
        """

        # print("e1", entities)

        # complete ids with all known variants
        for entity in self.entities:
            entity.ids = model.get_same_as_handler().get_same_as(entity.ids[0])

        # print("e2", self.entities)

        # merge entities
        new_entities = []
        for entity in self.entities:
            found: DialogEntity | False = False
            for e in new_entities:
                if entity.ids[0] in e.ids:
                    found = e
                    break

            if found != False:
                found.features = found.features | entity.features
                found.saliency = max(found.saliency, entity.saliency)
            else:
                new_entities.append(entity)

        # print("e3", new_entities)

        self.entities = new_entities

    def decay_saliency(self):
        for entity in self.entities:
            entity.saliency *= DECAY

    def find_index(self, id: Id):
        index = None
        for i, entity in enumerate(self.entities):
            for entity_id in entity.ids:
                if entity_id == id:
                    index = i
                    break
        return index

    def find_entity(self, id: Id):
        for entity in self.entities:
            for entity_id in entity.ids:
                if entity_id == id:
                    return entity
        return None

    def find_matching_entity(self, id: Id, features: dict[str, str]) -> DialogEntity | None:
        entity = self.find_entity(id)
        if not entity:
            return None

        matching_entities = self.get_salient_entities(features)

        # sort entities by decreasing saliency
        sorted_entities = sorted(matching_entities, key=lambda entity: entity.saliency, reverse=True)

        return sorted_entities[0] if len(sorted_entities) > 0 else None

    def get_salient_entities(self, features: dict[str, str]) -> list[Id]:
        salient_entities = []

        for entity in self.entities:
            if entity.saliency < THRESHOLD:
                continue
            ok = True
            for name, value in features.items():
                if name not in entity.features or entity.features[name] != value:
                    ok = False

            if ok:
                salient_entities.append(entity)

        return salient_entities

    def process_atoms(self, atoms: list[Atom], model):
        # todo: this should be done on syntactic functions rather than semantic ones
        # therefore it should process the parse tree
        print("process", atoms)
        for atom in atoms:

            relations = model.find_relations(atom.predicate)
            for relation in relations:
                for i, argument in enumerate(atom.arguments):
                    parameter = relation.parameters[i]
                    f = parameter.function
                    if f:
                        if isinstance(argument, Id):
                            self.update_saliency(argument, score[f])
                        else:
                            print("what about", argument)

    def update_saliency(self, id: Id, saliency: int):
        index = self.find_index(id)
        if index == None:
            self.entities.append(DialogEntity([id], saliency, {}))
        else:
            self.entities[index].saliency += saliency

        print("SOL")
        print(self.entities)
