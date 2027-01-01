# What utensils are on the counter?
intent_list(E1, Query) :-
    find_all(E1, Query, Elements),
    (
        not_empty(Elements),
        out('list', Elements)
    ;
        out('unknown')
    ).

# How do you make cookies?
intent_how(Action) :-
    find_all(Step, step(Action, Step), Steps),
    (
        not_empty(Steps),
        out('steps', Steps)
    ;
        out('unknown')
    ).

# Make cookies.
intent_command(Action) :-
    (
        scope(perform(Action)),
        out('done')
    ;
        out('unknown')
    ).
