# Hypothetical questions

This page shows how to let an application perform actions, and answer questions about what would happen if they were performed. The technique behind it is described in [Hypothetical situations: theory](../techniques/hypothetical-situations.md). The examples are from the application in `tests/integration/kitchen`.

    How do you make cookies?
    What utensils would I get dirty if I made cookies?
    What utensils would be left on the counter after I made cookies?
    Make cookies.

## Describe the actions

Write down the steps of an action, and what it changes. These are ordinary [deductions](execution.md), and the names `step`, `starts` and `ends` are just a choice of this application:

    step(make(E1, 'cookies'), put(E1, 'bowl', 'counter')).
    step(make(E1, 'cookies'), mix(E1, 'dough', 'spoon')).

    ends(put(_, E1, _), at(E1, E2)) :- at(E1, E2).
    starts(put(_, E1, E2), at(E1, E2)).
    starts(mix(_, _, Tool), dirty(Tool)).

The steps are performed in the order of the rules. These rules perform any action:

    perform(Action) :- step(Action, Step), perform(Step).
    perform(Action) :- ends(Action, State), remove(State).
    perform(Action) :- starts(Action, State), store(State).

## Store and remove

`store` adds facts, and `remove` removes them. The facts can't contain variables. To remove facts, their relation needs a `remove_function`, next to its `write_function`:

```python
Relation(
    "at",
    parameters=[Parameter("thing", str), Parameter("place", str)],
    query_function=self.common_query,
    write_function=self.common_write,
    remove_function=self.common_remove,
)
```

It is called in the same way as the `write_function`, with the arguments of the fact. In a `PlainReadWriteModule`, use `remove_atom`:

```python
def common_remove(self, arguments: list, context: ExecutionContext):
    self.remove_atom(Atom(context.relation.predicate, *arguments))
```

## Suppose

`suppose(Actions, Query)` performs the actions in an imagined situation, and gives the results of the query in that situation. The stored facts don't change:

    # what would be on the counter?
    suppose(perform(make('you', 'cookies')), at(E1, 'counter'))

In the read grammar:

    {
        "syn": "s(E1) -> 'what' noun(E1) 'would' 'be' 'left' state(E1) 'after' 'i' make(E1)+'?'",
        "sem": lambda noun, state, make: Atom(
            "intent_list", E1, [Atom("suppose", [Atom("perform", [make])], [noun, state])]
        ),
    },

If one of the actions gives no results, `suppose` doesn't either. So there is no answer to a question about soup, if there is no recipe for it.

The command "Make cookies." uses the same rules, without `suppose`:

    intent_command(Action) :- scope(perform(Action)), out('done').

`perform` has a result for each change. `scope` makes sure that there is a single answer.

Only `store` and `remove` are imagined. An action that does something else, like sending a message or calling `out`, really does this, even within `suppose`.

## Questions about the steps

A question about what happens along the way needs no `suppose`. Look at the steps:

    # what would get dirty?
    part(make('you', 'cookies'), Step), starts(Step, State), State = dirty(E1)

Write `State = dirty(E1)`, and not `starts(Step, dirty(E1))`. A variable inside an embedded atom doesn't get a value from a rule.
