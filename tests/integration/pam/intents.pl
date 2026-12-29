intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    resolve_anaphora(Reified, Resolved, Unresolved),
    induce_facts(Reified),
    analyze_plans(Reified),
    # log_nodes(),
    out('understood').

intent_explanation(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        explain(Resolved, Explanation),
        out('explanation', Explanation)
    ;
        out('unknown')
    ).

intent_consequences(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_consequences(Resolved, Consequence),
        out('consequences', Consequence)
    ;
        out('unknown')
    ).

intent_happened(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_consequences(Resolved, Consequence),
        out('happened', Consequence)
    ;
        out('unknown')
    ).

intent_method(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_plan(Resolved, Steps),
        out('method', Steps)
    ;
        out('unknown')
    ).
