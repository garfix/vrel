from vrel.core.Solver import Solver
from vrel.core.constants import RESOLVE_NAME
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.Variable import Variable
from vrel.interface.SomeModel import SomeModel


def have_different_names(id1: Id, id2: Id, model: SomeModel) -> bool:
    """
    John is not Bill: if both entities have a name, but no name in common, they are different entities
    """
    names1 = get_names(id1, model)
    names2 = get_names(id2, model)

    if len(names1) == 0 or len(names2) == 0:
        return False

    for name in names1:
        if name in names2:
            return False
    return True


def get_names(id: Id, model: SomeModel) -> list[str]:
    """
    Returns the names of the entity, by any of its ids
    """
    # an application without names
    if len(model.find_relations(RESOLVE_NAME)) == 0:
        return []

    names = []
    for variant in model.get_same_as_handler().get_same_as(id):
        for binding in Solver(model).solve([Atom(RESOLVE_NAME, variant, Variable("Name"))]):
            names.append(binding["Name"])
    return names
