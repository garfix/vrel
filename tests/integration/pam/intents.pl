intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    resolve_anaphora(Reified),
    induce_facts(Reified),
    analyze_plans(Reified),
    # log_nodes(),
    out('understood').

intent_explanation(Question, C1) :-
    reify(Question, Reified),
    resolve_anaphora(Reified),
    explain(Question, C1, Explanation),
    out('explanation', Explanation).

intent_consequences(Question, C1) :-
    reify(Question, Reified),
    resolve_anaphora(Reified),
    find_consequences(Question, C1, Consequence),
    out('consequences', Consequence).

intent_happened(Question, C1) :-
    reify(Question, Reified),
    resolve_anaphora(Reified),
    (
        find_consequences(Question, C1, Consequence),
        out('happened', Consequence)
    ;
        out('unknown')
    ).

intent_method(Question, C1) :-
    reify(Question, Reified),
    resolve_anaphora(Reified),
    (
        find_plan(Question, C1, Plan),
        out('method', Plan)
    ;
        out('unknown')
    ).
