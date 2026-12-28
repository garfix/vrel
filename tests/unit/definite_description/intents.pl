intent_grasp(Sem) :-
    resolve_anaphora(Sem, Resolved, Unresolved),
    (
        not_empty(Unresolved),
        out('unresolved', Unresolved)
    ;
        create_query(Resolved, Query),
        exec(Query),
        out('grasped')
    ;
        out('no_such_thing')
    ).
