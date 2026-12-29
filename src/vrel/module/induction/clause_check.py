from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.interface.SomeModel import SomeModel
from vrel.interface.SomeSameAsHandler import SomeSameAsHandler
from vrel.module.induction.name_check import have_different_names


def can_be_identical(binding1: dict, binding2: dict, dialog: list[Atom], model: SomeModel) -> bool:
    """
    Two bindings give two values to the same variable. Can these values be the same entities?
    """
    for variable in binding1:
        if variable in binding2:
            value1 = binding1[variable]
            value2 = binding2[variable]
            if isinstance(value1, Id) and isinstance(value2, Id):
                if are_different(value1, value2, dialog, model.get_same_as_handler()):
                    return False
                if have_different_names(value1, value2, model):
                    return False
    return True


def are_different(id1: Id, id2: Id, dialog: list[Atom], same_as_handler: SomeSameAsHandler) -> bool:
    """
    Two participants in one clause are different entities,
    unless they are already known to be the same, as in "John saw himself"
    """
    variants1 = same_as_handler.get_same_as(id1)
    variants2 = same_as_handler.get_same_as(id2)

    if id2 in variants1:
        return False

    for participants in get_clauses(dialog):
        if has_common_id(participants, variants1) and has_common_id(participants, variants2):
            return True

    return False


def get_clauses(dialog: list[Atom]) -> list[list[Id]]:
    """
    Returns the participants of each clause: the ids in all atoms that have the same first argument, the event.
    pull_over(event, John), to(event, farmer) => [event, John, farmer]
    """
    clauses = {}
    for atom in dialog:
        if len(atom.arguments) > 0 and isinstance(atom.arguments[0], Id):
            event = atom.arguments[0]
            if event not in clauses:
                clauses[event] = []
            for argument in atom.arguments:
                if isinstance(argument, Id):
                    clauses[event].append(argument)
    return list(clauses.values())


def has_common_id(ids1: list[Id], ids2: list[Id]) -> bool:
    for id in ids1:
        if id in ids2:
            return True
    return False
