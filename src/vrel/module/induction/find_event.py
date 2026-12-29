from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.interface.SomeModel import SomeModel
from vrel.module.PlainReadWriteModule import PlainReadWriteModule
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.populate import populate
from vrel.module.transform.query import make_query


def find_event(
    question: list[Atom],
    nodes: list[ExplanationNode],
    induction_model: SomeModel,
    event_memory: PlainReadWriteModule,
    dialog: list[Atom],
) -> tuple[ExplanationNode | None, dict]:
    """
    Finds the node of the event that the question is about,
    and a binding of the variables in the question to the entities in the story
    """
    query = make_query(question)

    for node in nodes:
        # an expected plan has not happened
        if node.is_expected:
            continue

        bindings = match_event(query, make_query(node.atom), induction_model, event_memory, dialog)
        if len(bindings) > 0:
            return node, bindings[0]

    return None, {}


def match_event(
    query: list[Atom],
    event: list[Atom],
    induction_model: SomeModel,
    event_memory: PlainReadWriteModule,
    dialog: list[Atom],
) -> list[dict]:
    solver = Solver(induction_model)

    bindings = [{}]
    for i, atom in enumerate(query):
        new_bindings = []
        for binding in bindings:
            # todo: this is just absurdly inefficient
            # the first atom is about the event itself, not about an embedded clause: "he asked if he would give it"
            populate(event_memory, event[:1] if i == 0 else event)
            results = solver.solve_single(atom, binding)

            if len(results) == 0:
                if i == 0:
                    return []

                # if the event yields no results, try the dialog
                populate(event_memory, dialog)
                results = solver.solve_single(atom, binding)

            new_bindings.extend(results)

        bindings = new_bindings

    return bindings
