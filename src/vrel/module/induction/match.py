from vrel.core.Solver import Solver
from vrel.core.functions.terms import bind_variables
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.InferenceRule import InferenceRule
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
    populate(event_memory, current_subject)

    solver = Solver(induction_model)

    bound = bind_variables(pattern, binding)

    results = solver.solve(bound)

    return results[0] if len(results) > 0 else None
