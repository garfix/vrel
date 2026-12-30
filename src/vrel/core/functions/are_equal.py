from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.interface.SomeSameAsHandler import SomeSameAsHandler


def are_equal(term1: any, term2: any, same_as_handler: SomeSameAsHandler | None) -> bool:
    """
    Two terms are equal if they only differ in the ids they use for the same entities
    same_as_handler: knows which ids are the same entity; None: each id is a different entity
    """
    # id
    if isinstance(term1, Id) and isinstance(term2, Id):
        return term1 == term2 or (same_as_handler is not None and same_as_handler.same_as(term1, term2))
    # atom
    elif isinstance(term1, Atom) and isinstance(term2, Atom):
        return term1.predicate == term2.predicate and are_equal(term1.arguments, term2.arguments, same_as_handler)
    # list
    elif isinstance(term1, list) and isinstance(term2, list):
        if len(term1) != len(term2):
            return False
        for element1, element2 in zip(term1, term2):
            if not are_equal(element1, element2, same_as_handler):
                return False
        return True
    # other
    else:
        return term1 == term2
