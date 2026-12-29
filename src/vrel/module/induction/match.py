from vrel.core.Solver import Solver
from vrel.core.functions.terms import bind_variables
from vrel.entity.Atom import Atom
from vrel.interface.SomeModel import SomeModel
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.induction.populate import populate


def match(
    pattern: list[Atom],
    current_subject: list[Atom],
    binding: dict,
    induction_model: SomeModel,
    event_memory: PlainReadWriteModule,
):
    """
    Returns the first binding for which the pattern matches; None: there isn't any
    """
    results = match_all(pattern, current_subject, binding, induction_model, event_memory)
    return results[0] if len(results) > 0 else None


def match_all(
    pattern: list[Atom],
    current_subject: list[Atom],
    binding: dict,
    induction_model: SomeModel,
    event_memory: PlainReadWriteModule,
) -> list[dict]:
    """
    Returns all bindings for which the pattern matches
    """
    populate(event_memory, current_subject)
    return Solver(induction_model).solve(bind_variables(pattern, binding))
