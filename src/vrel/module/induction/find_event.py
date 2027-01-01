from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.Situation import Situation
from vrel.interface.SomeModel import SomeModel
from vrel.interface.SomeModule import SomeModule
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.transform.query import make_query


def find_event(
    question: list[Atom],
    nodes: list[ExplanationNode],
    dialog: list[Atom],
    fact_modules: list[SomeModule],
    model: SomeModel,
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

        bindings = match_event(query, make_query(node.atom), dialog, fact_modules, model)
        if len(bindings) > 0:
            return node, bindings[0]

    return None, {}


def match_event(
    query: list[Atom],
    event: list[Atom],
    dialog: list[Atom],
    fact_modules: list[SomeModule],
    model: SomeModel,
) -> list[dict]:
    bindings = [{}]
    for i, atom in enumerate(query):
        new_bindings = []
        for binding in bindings:
            # the first atom is about the event itself, not about an embedded clause: "he asked if he would give it"
            facts = event[:1] if i == 0 else event
            results = Solver(model, situation=Situation(facts, fact_modules)).solve_single(atom, binding)

            if len(results) == 0:
                if i == 0:
                    return []

                # if the event yields no results, try the dialog
                results = Solver(model, situation=Situation(dialog, fact_modules)).solve_single(atom, binding)

            new_bindings.extend(results)

        bindings = new_bindings

    return bindings
