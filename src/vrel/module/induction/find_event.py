from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.interface.SomeModel import SomeModel
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.transform.query import make_query


def find_event(
    question: list[Atom], nodes: list[ExplanationNode], induction_model: SomeModel, dialog: list[Atom]
) -> tuple[ExplanationNode | None, dict]:
    """
    Finds the node of the event that the question is about,
    and a binding of the variables in the question to the entities in the story
    """
    query = make_query(question)

    for node in nodes:
        bindings = match_event(query, make_query(node.get_atom()), induction_model, dialog)
        if len(bindings) > 0:
            return node, bindings[0]

    return None, {}


def match_event(query: list[Atom], event: list[Atom], induction_model: SomeModel, dialog: list[Atom]) -> list[dict]:
    # todo should not be fixed
    module = induction_model.modules[2]
    solver = Solver(induction_model)

    bindings = [{}]
    for i, atom in enumerate(query):
        new_bindings = []
        for binding in bindings:
            # todo: this is just absurdly inefficient
            populate(module, event)
            results = solver.solve_single(atom, binding)

            if len(results) == 0:
                # the top-level predicate should always match the event itself
                if i == 0:
                    return []

                # if the event yields no results, try the dialog
                populate(module, dialog)
                results = solver.solve_single(atom, binding)

            new_bindings.extend(results)

        bindings = new_bindings

    return bindings


def populate(module, atoms: list[Atom]):
    module.clear()
    for atom in atoms:
        module.add_atom(atom)
