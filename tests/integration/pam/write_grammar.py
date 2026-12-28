from vrel.core.constants import E1, E2, E3, UNIFICATION
from vrel.entity.Atom import Atom
from vrel.entity.Variable import Variable

Explanation = Variable("Explanation")
Consequence = Variable("Consequence")
Goal = Variable("Goal")
Action = Variable("Action")
Event = Variable("Event")
Method = Variable("Method")
Plan = Variable("Plan")
Name = Variable("Name")


def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> 'OK'",
            "if": [Atom("last_output", "understood")],
        },
        {
            "syn": "s() -> 'Because' reason(Explanation)",
            "if": [Atom("last_output", "explanation", Explanation)],
        },
        {
            "syn": "s() -> 'This enabled' action(Consequence)+'.'",
            "if": [Atom("last_output", "consequences", Consequence)],
        },
        {
            "syn": "s() -> event(Consequence)+'.'",
            "if": [Atom("last_output", "happened", Consequence)],
            "post": lambda sentence: sentence[0].upper() + sentence[1:],
        },
        {
            "syn": "s() -> plan(Plan)+'.'",
            "if": [Atom("last_output", "method", Method), Atom(UNIFICATION, Method, Atom("plan", Plan))],
            "post": lambda sentence: sentence[0].upper() + sentence[1:],
        },
        {
            "syn": "s() -> 'I don\\'t know.'",
            "if": [Atom("last_output", "unknown")],
        },
        {
            "syn": "reason(Explanation) -> goal(Goal)",
            "if": [Atom(UNIFICATION, Explanation, Atom("goal", Goal))],
        },
        # goals
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'know' 'the' 'distance' 'to' 'a' 'restaurant'+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("know", E1, [Atom("fact", [Atom("distance", "restaurant")])])],
                )
            ],
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'know' 'where' was(E1)+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("know", Event, E1, [Atom("location", E2)])],
                )
            ],
        },
        {
            "syn": "was(E1) -> sub:desc(E1) 'was'",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'get' 'someplace'+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("be_at", Event, E1, E2)],
                )
            ],
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'rob' obj:desc_object(E2)+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("rob", Event, E1, E2)],
                )
            ],
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'needed' 'to' 'get' 'some' 'money'+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("have", Event, E1, "money")],
                )
            ],
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'didn\\'t' 'want' 'to' 'get' 'hurt'+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("not", [Atom("hurt", Event, E1)])],
                )
            ],
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'didn\\'t' 'want' 'to' 'get' 'caught'+'.'",
            "if": [
                Atom(
                    UNIFICATION,
                    Goal,
                    [Atom("not", [Atom("caught", Event, E1)])],
                )
            ],
        },
        # actions
        {
            "syn": "action(Action) -> obj:desc_object(E1) 'to' ask(E1, E2, E3)",
            "if": [
                Atom(
                    UNIFICATION,
                    Action,
                    Atom("ask", Event, E1, E2, E3),
                )
            ],
        },
        {
            "syn": "ask(sub:E1, E2, E3) -> 'ask' obj:desc_object(E2) iobj:desc_indirect_object(E3)",
        },
        # plans
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'drove' 'over' 'to' obj:desc_object(E2)",
            "if": [
                Atom(
                    UNIFICATION,
                    Plan,
                    [Atom("use_vehicle", Event, E1, E2)],
                )
            ],
        },
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'walked' 'to' obl:desc_object(E2)",
            "if": [
                Atom(
                    UNIFICATION,
                    Plan,
                    [Atom("walk_to", Event, E1, E2)],
                )
            ],
        },
        # events
        {
            "syn": "event(Event) -> sub:desc(E1) 'asked' obj:desc_object(E2) 'to' tell(E2, E1, E3)",
            "if": [
                Atom(
                    UNIFICATION,
                    Event,
                    Atom("ask", Action, E1, E2, E3),
                )
            ],
        },
        {
            "syn": "tell(sub:E1, E2, E3) -> 'tell' obj:desc_object(E2) iobj:desc_indirect_object(E3)",
        },
        # subjects
        {
            "syn": "desc(E1) -> 'she'",
            "if": [
                Atom(
                    "check_pronoun",
                    E1,
                    E2,
                    [Atom("female", E2)],
                )
            ],
        },
        {
            "syn": "desc(E1) -> 'he'",
            "if": [
                Atom(
                    "check_pronoun",
                    E1,
                    E2,
                    [Atom("male", E2)],
                )
            ],
        },
        {
            "syn": "desc(E1) -> literal(Name)",
            "if": [Atom("resolve_name", E1, Name)],
        },
        {
            "syn": "desc(E1) -> 'the' 'farmer'",
            "if": [Atom("farmer", E1)],
        },
        {
            "syn": "desc(E1) -> 'the' 'shopkeeper'",
            "if": [Atom("owner", E1)],
        },
        {
            "syn": "desc(E1) -> 'they'",
        },
        {
            "syn": "desc_object(E1) -> 'her'",
            "if": [
                Atom(
                    "check_pronoun",
                    E1,
                    E2,
                    [Atom("female", E2)],
                )
            ],
        },
        {
            "syn": "desc_object(E1) -> 'him'",
            "if": [
                Atom(
                    "check_pronoun",
                    E1,
                    E2,
                    [Atom("male", E2)],
                )
            ],
        },
        {
            "syn": "desc_object(E1) -> literal(Name)",
            "if": [Atom("resolve_name", E1, Name)],
        },
        {
            "syn": "desc_object(E1) -> 'the' 'farmer'",
            "if": [Atom("farmer", E1)],
        },
        {
            "syn": "desc_object(E1) -> 'the' 'liquor' 'store'",
            "if": [Atom("liquor_store", E1)],
        },
        {
            "syn": "desc_object(E1) -> 'them'",
        },
        # indirect objects
        {
            "syn": "desc_indirect_object(E1) -> 'where' event(Event)",
            "if": [Atom("where", E1, Event)],
        },
        {
            "syn": "desc_indirect_object(E1) -> 'something'",
        },
        {
            "syn": "event(Event) -> sub:desc(E1) 'was'",
            "if": [Atom("be", Event, E1)],
        },
    ]
