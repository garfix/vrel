from vrel.core.functions.are_equal import are_equal
from vrel.entity.Atom import Atom
from vrel.entity.Variable import Variable
from vrel.interface.SomeSameAsHandler import SomeSameAsHandler


def unification(
    term1: any, term2: any, binding: dict, same_as_handler: SomeSameAsHandler | None = None
) -> dict | None:
    """
    Extends the binding of variables in such a way that both terms are equal; None: this is not possible
    same_as_handler: knows which ids are the same entity; None: each id is a different entity
    """
    if binding is None:
        return None

    # `_` matches anything, and is not bound
    if is_anonymous(term1) or is_anonymous(term2):
        return binding

    # list: matches if either all atoms of term1 match with term2, or all atoms of term2 match with term1 (or both)
    if isinstance(term1, list) and isinstance(term2, list):
        binding = unify_lists(term1, term2, binding, same_as_handler)
    # tuple
    elif isinstance(term1, tuple) and isinstance(term2, tuple):
        binding = unify_tuples(term1, term2, binding, same_as_handler)
    # atom
    elif isinstance(term1, Atom) and isinstance(term2, Atom):
        binding = unify_atoms(term1, term2, binding, same_as_handler)
    # variables
    elif isinstance(term1, Variable) and isinstance(term2, Variable):
        binding = unify_variables(term1, term2, binding, same_as_handler)
    # single variable
    elif isinstance(term2, Variable):
        binding = unify_variable_with_nonvar(term2, term1, binding, same_as_handler)
    elif isinstance(term1, Variable):
        binding = unify_variable_with_nonvar(term1, term2, binding, same_as_handler)
    # other
    elif not are_equal(term1, term2, same_as_handler):
        binding = None

    return binding


def is_anonymous(term: any) -> bool:
    return isinstance(term, Variable) and term.is_anonymous()


def unify_lists(term1: list, term2: list, binding: dict, same_as_handler: SomeSameAsHandler | None):
    if all(isinstance(x, Atom) for x in term1) and all(isinstance(x, Atom) for x in term2):
        return unify_atom_lists(term1, term2, binding, same_as_handler)
    else:
        if len(term1) != len(term2):
            binding = None
        else:
            for arg1, arg2 in zip(term1, term2):
                binding = unify_bindings(binding, unification(arg1, arg2, binding, same_as_handler), same_as_handler)

    return binding


def unify_atom_lists(term1: list, term2: list, binding: dict, same_as_handler: SomeSameAsHandler | None):
    matches1 = {}
    matches2 = {}
    for i2, a2 in enumerate(term2):
        for i1, a1 in enumerate(term1):
            sub = unification(a1, a2, binding, same_as_handler)
            if sub is not None:
                matches1[i1] = True
                matches2[i2] = True
                binding = unify_bindings(binding, sub, same_as_handler)
    if len(matches1) != len(term1) and len(matches2) != len(term2):
        binding = None

    return binding


def unify_tuples(term1: tuple, term2: tuple, binding: dict, same_as_handler: SomeSameAsHandler | None):
    if len(term1) != len(term2):
        binding = None
    else:
        for arg1, arg2 in zip(term1, term2):
            binding = unify_bindings(binding, unification(arg1, arg2, binding, same_as_handler), same_as_handler)

    return binding


def unify_atoms(term1: Atom, term2: Atom, binding: dict, same_as_handler: SomeSameAsHandler | None):
    if term1.predicate != term2.predicate:
        binding = None
    elif len(term1.arguments) != len(term2.arguments):
        binding = None
    else:
        for arg1, arg2 in zip(term1.arguments, term2.arguments):
            binding = unify_bindings(binding, unification(arg1, arg2, binding, same_as_handler), same_as_handler)

    return binding


def unify_variables(term1: Variable, term2: Variable, binding: dict, same_as_handler: SomeSameAsHandler | None):
    deref1 = dereference(term1, binding)
    deref2 = dereference(term2, binding)

    if isinstance(deref1, Variable) and isinstance(deref2, Variable):
        if deref1.name == deref2.name:
            return binding
        # bind any one variable to the other
        binding = unify_bindings(binding, {deref1.name: deref2}, same_as_handler)
    elif isinstance(deref1, Variable):
        binding = unify_bindings(binding, {deref1.name: deref2}, same_as_handler)
    elif isinstance(deref2, Variable):
        binding = unify_bindings(binding, {deref2.name: deref1}, same_as_handler)
    else:
        binding = unification(deref1, deref2, binding, same_as_handler)

    return binding


def unify_variable_with_nonvar(term1: Variable, term2: any, binding: dict, same_as_handler: SomeSameAsHandler | None):
    deref1 = dereference(term1, binding)

    if isinstance(deref1, Variable):
        binding = unify_bindings(binding, {deref1.name: term2}, same_as_handler)
    else:
        binding = unification(deref1, term2, binding, same_as_handler)

    return binding


def dereference(term: any, binding: dict):
    value = term
    while isinstance(value, Variable) and value.name in binding:
        value = binding[value.name]

    return value


def unify_bindings(old_binding: dict, new_binding: dict, same_as_handler: SomeSameAsHandler | None) -> dict | None:
    if old_binding is None:
        return None
    if new_binding is None:
        return None

    for key, value in new_binding.items():
        if key in old_binding:
            if not are_equal(old_binding[key], value, same_as_handler):
                return None

    return old_binding | new_binding
