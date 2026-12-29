intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    induce_facts(Reified),
    find_readings(Story, Readings),
    analyze_plans(Readings, Identities),
    store(Identities),
    out('understood').

intent_explanation(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        explain(Resolved, Explanation),
        out('explanation', Explanation)
    ;
        out('unknown')
    ).

intent_choice(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        explain_choice(Resolved, Explanation),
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

intent_what_if_not(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    (
        find_prevented_goal(Resolved, Goal),
        out('possible', Goal)
    ;
        out('unknown')
    ).
