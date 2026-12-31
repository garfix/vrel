from vrel.core.constants import COMBINED, SEPARATE
from vrel.entity.Atom import Atom
from vrel.entity.Variable import Variable

"""
Turns a list of sentence molecules into a queryable list of atoms.
- Determiners are applied and removed from the atom
- Modifiers are added to the list and removed from the atom
- The first argument of an atom has the widest scope, whether it has a determiner or not

    input (example):

    (have
        A1. $1
        A2. $2
        M1. (parent
            A1. $1
            M1. (determiner
                A1. (all)))
            M2. <modifier_clause_p>
        M2. (child
            A1. $2
            M1. (determiner
                A1. (equals
                    A1. 2))))
            M2. <modifier_clause_c>

    output:

    [
        (all
            A1. $1
            A2. [
                (parent
                    A1. $1
                    M2. <modifier_clause_p>))
            ]
            A3. [
                (det_equals
                    A1. [
                        (child
                            A1. $2
                            M2. <modifier_clause_c>)
                        (have
                            A1. $1
                            A2. $2)
                    ]
                    A2. 2)
            ])
    ]
"""


def make_query(term: any) -> list[Atom]:

    if isinstance(term, list):
        result = []
        for element in term:
            result.extend(make_query(element))
        return result

    elif isinstance(term, Atom):

        atom = term

        new_atom = atom.copy()
        new_atom.arguments = [make_query(arg) for arg in atom.arguments]
        new_atom.modifiers = []
        new_atom.determiner = None

        # the conditions, and the quantifications: these come last, because they need the variables of the conditions
        conditions = [new_atom]
        quantifications = []

        # from the last argument to the first: the first one gets the widest scope
        for arg in reversed(atom.arguments):
            for mod in atom.modifiers:
                if isinstance(arg, Variable) and get_linked_argument(atom, mod.atom) == arg:
                    if mod.atom.determiner is None:
                        conditions.extend(make_query(mod.atom))
                    else:
                        quantifications = [create_quantification(conditions + quantifications, mod.atom)]
                        conditions = []

        # a modifier that isn't linked to an argument may need the variables of the other modifiers
        for mod in atom.modifiers:
            if get_linked_argument(atom, mod.atom) is None:
                conditions.extend(make_query(mod.atom))

        return conditions + quantifications

    else:
        return term


def get_linked_argument(atom: Atom, modifier: Atom) -> Variable | None:
    """
    Returns the last argument of `atom` that is also an argument of `modifier`
    """
    for arg in reversed(atom.arguments):
        if isinstance(arg, Variable) and arg in modifier.arguments:
            return arg
    return None


def create_quantification(body: list[Atom], np_with_determiner: Atom):
    # get the determiner atom from the argument
    det = np_with_determiner.determiner

    # the scoping argument may itself contain scoping, so recurse into it
    range = make_query(np_with_determiner)

    # bind the range and body
    q_atom = det.copy()

    if det.arguments[1] == COMBINED:
        q_atom.arguments = [det.arguments[0], range + body, *det.arguments[2:]]
    elif det.arguments[1] == SEPARATE:
        q_atom.arguments = [det.arguments[0], range, body, *det.arguments[2:]]
    else:
        raise Exception(f"Unknown sentinel: {det.arguments[1]}")

    return q_atom
