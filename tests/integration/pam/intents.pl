intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    resolve_anaphora(Reified, Resolved, Unresolved),
    induce_facts(Reified),
    analyze_plans(Reified),
    # log_nodes(),
    out('understood').

intent_explanation(Question, C1) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        explain(Resolved, C1, Explanation),
        out('explanation', Explanation)
    ;
        out('unknown')
    ).

intent_consequences(Question, C1) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_consequences(Resolved, C1, Consequence),
        out('consequences', Consequence)
    ;
        out('unknown')
    ).

intent_happened(Question, C1) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_consequences(Resolved, C1, Consequence),
        out('happened', Consequence)
    ;
        out('unknown')
    ).

intent_method(Question, C1) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_plan(Resolved, C1, Plan),
        out('method', Plan)
    ;
        out('unknown')
    ).
