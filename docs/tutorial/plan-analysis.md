# Plan analysis

This page shows how to let an application find the plans and goals of the people in a story, and answer questions about them. The technique behind it is described in [Plan analysis: theory](../techniques/plan-analysis.md). The examples are from the application in `tests/integration/pam`.

## Set up the module

The `InductionModule` needs the module that stores the facts of the story, and the rules for plan analysis. Like any other module, it is a part of the model.

```python
facts = PAMModule()
inductions = InductionModule(facts, load_induction_rules(path / "plan_analysis.pl"))

model = Model([facts, inferences, inductions, same_as, pronouns])
```

The module analyzes one event at a time. To find out if a rule fits an event, it must leave the rest of the story out. So it uses the solver with a [situation](execution.md#situations), in which only this event is true. The deductions and the `same_as` relations still apply.

In a situation, all relations of the facts module are replaced. So place a relation that calculates something, and that is needed in a rule, in another module.

## Analyze a story

Call `analyze_plans` with the readings of a sentence. A reading tells who the pronouns refer to; `find_readings` lists all possibilities (see [Pronouns](pronouns.md#stories)). `analyze_plans` chooses the first one that it can explain, and returns its identities: the `same_as` atoms that must be stored. A sentence may describe several events, as in "He got a gun **and** walked into the liquor store". They are analyzed one by one, from left to right.

    intent_understand(Story) :-
        reify(Story, Reified),
        create_records(Reified, Records),
        store(Records),
        find_readings(Story, Readings),
        analyze_plans(Readings, Identities),
        store(Identities),
        out('understood').

Call `log_nodes()` after it to see the resulting events, plans and goals.

## Write the rules

The rules are in `plan_analysis.pl`. `A => B` means: `A` **can be explained by** `B`. Read it as "`A`, possibly because of `B`".

The arrow is not a logical implication. This rule doesn't say that everyone who wants money is going to rob something, or that everyone who robs a place does it for the money:

    goal(E1, rob(_, E1, E2)) => goal(E1, have(_, E1, 'money')).

It says that _if_ someone wants to rob a place, wanting money is a possible reason. There can be several rules with the same left-hand side, one for each possible reason. A rule is only used if its reason fits the story; otherwise the next rule is tried.

These are the concepts in the rules:

| Concept        | Form                                      | Where it comes from                       |
| -------------- | ----------------------------------------- | ----------------------------------------- |
| event or state | any other atom                            | the story, or a deduction                 |
| plan           | `plan(Action)`                            | the rules                                 |
| goal           | `goal(Person, State)`                     | the rules                                 |
| conflict       | `conflict(Goal1, Goal2, Resource, Owner)` | the analyzer, see [Conflicts](#conflicts) |

A goal has two arguments: the person whose goal it is, and what this person wants.

The library defines `plan`, `goal` and `conflict`. The application defines the events and states.

An argument that plays no role in the rule is written as `_`. It can be anything, and each `_` can be something else. In most rules this is the event itself.

An argument can be an atom, as in `goal(E1, have(_, E1, E2))`. A comma always separates arguments. If a single argument consists of several atoms, place these in brackets: `check_pronoun(E1, E2, (male(E2), owns(E2, Noun)))`.

    # event => plan
    get(_, E1, E2), gun(E2) => plan(obtain(_, E1, 'gun')).

    # plan => goal
    plan(obtain(_, E1, 'gun')) => goal(E1, have(_, E1, 'gun')).

    # goal => purpose: another goal or plan
    goal(E1, rob(_, E1, E2)) => goal(E1, have(_, E1, 'money')).

    # goal => cause: an event, state or conflict
    goal(E1, have(_, E1, 'money')) => want(_, E1, E2), money(E2).
    goal(E2, not(hurt(_, E2))) => threaten(_, E1, E2).

Some things to keep in mind:

- **End in something known.** A chain of rules must end in something that the story tells. So "John wanted money" is on the right-hand side of a rule, not on the left. If the chain doesn't end there, its goals and plans are not remembered. The exception is a chain that ends in a theme (see below).
- **Defaults come first.** The last rule that applies is tried first. So place `leave(_, E1) => plan(walk_away(_, E1))` above the rules for more specific ways to leave.

The first atom on the left-hand side is the event, plan or goal itself. The other atoms are conditions. They hold if they are told anywhere in the story, or can be deduced:

    # the guide was mentioned when Willa picked it up
    plan(read(_, E1, E2)), restaurant_guide(E2) => goal(E1, know(_, E1, location('restaurant'))).

A condition inside `plan()` or `goal()` is an error.

A condition may also be about an embedded clause. This rule tells who gives the bicycle to whom in "he asked him if he would give it to him":

    # Bill would give it to John
    ask(_, E1, E2, C2), give(C2, E2, E3, E1) => plan(request(_, E1, E2, E3)).

Use the same variable for the same person, so that the rule fits only one reading. People with different names are never the same, if the application has a `resolve_name` relation that also finds the name of an id. And be precise: a rule that also fits the wrong reading, causes the wrong referents.

### Conflicts

If the plans for two goals need the same resource for a different use, and there is not enough of it, these goals are in conflict. The analyzer finds this by itself, and adds `conflict(Goal1, Goal2, Resource, Owner)`. Which resources are needed and short is told by [deductions](#write-the-deductions). When one of the plans is carried out, the other one fails. Its goal can still be reached by another plan that doesn't need the resource.

For example, John wants to watch the football game, but he also has to write a paper, and there is no time for both. The two goals belong to the same person here, but they can also belong to two people:

    conflict(goal(John, <see the game>), goal(John, <hand in the paper>), 'time', John)

A conflict can be the reason for a new goal. If John asks for an extension, it is because he wants more time, and he wants more time because of the conflict:

    # someone may want more of something, because there is not enough of it for two goals
    goal(E1, have_more(_, R1, E1)) => conflict(_, _, R1, E1).
    plan(extend_deadline(_, E1)) => goal(E1, have_more(_, 'time', E1)).
    ask_for(_, E1, E2), extension(E2) => plan(extend_deadline(_, E1)).

The first rule only needs to know what is short (`R1`), and whose it is (`E1`). Which two goals are in conflict doesn't matter, so these arguments are `_`.

The rule doesn't say that there is a conflict whenever someone wants more of something. People can want more money for many reasons. If the story has no conflict about it, this rule isn't used. Add a rule for each other reason that your stories need.

A conflict is only noticed if there is an expected plan for both goals, so tell which plan is expected for a goal in the story:

    want(_, E1, C2), watch(C2, E1, E2) -> plan(watch(_, E1, E2)) => goal(E1, see(_, E1, E2)).

### Kinds of things

If it doesn't matter which thing it is, use the noun and not the thing itself. This says that John bought a television because he wanted to have one:

    plan(buy(_, E1, N1)) => goal(E1, have(_, E1, N1)).
    buy(_, E1, E2), resolve_noun(E2, N1) => plan(buy(_, E1, N1)).

### Preventing something

Use `not` for a goal to prevent something. Its cause can be a warning, in which the danger is an embedded clause:

    # he was told that his license would be taken away
    goal(E1, not(lose(_, E1, E3))) => tell(_, E4, E1, C3), take_away(C3, E5, E3), of(E3, E1).

    # prevent it by preventing the fine, if he was told that a violation would lead to it
    goal(E1, not(fine(_, E2, E1))), take_away(C3, E4, E3), if(C3, C4), get(C4, E1, E5), violation(E5)
        => goal(E1, not(lose(_, E1, E3))).

If the prevented event is a plan, the goal is fulfilled when that plan fails. Otherwise a goal with `not` is never fulfilled.

Someone can also prevent the plan of an opponent. The deduction `opponent` finds the two people in a conflict; use a rule for each order:

    # in deductions.pl
    opponent(E1, E2, E3) :- conflict(goal(E1, _), goal(E2, _), _, E3).
    opponent(E1, E2, E3) :- conflict(goal(E2, _), goal(E1, _), _, E3).

    # in plan_analysis.pl: it is the goal of E1 that E2 doesn't race
    goal(E1, not(race(_, E2, E3))) => opponent(E1, E2, E3).

Or keep the opponent from knowing something. What someone knows can be a part of a goal:

    # an opponent can only act on what they know
    goal(E1, not(know(_, E2, location(E1)))) => opponent(E1, E2, E3).
    # who hears someone, knows where they are
    goal(E1, not(hear(_, E2, E1))) => goal(E1, not(know(_, E2, location(E1)))).

### Manner

The way in which something is done is explained separately. In the read grammar, add it to `intent_understand` as an event of its own, with the same event variable:

    {
        # John walked over to the treasure quietly.
        "syn": "decl(C1) -> sub:np(E1) pred:vp(C1, E1) adverb(C1, E1)+'.'",
        "sem": lambda np, vp, adverb: Atom("intent_understand", [vp.mod(np), adverb]),
    },
    {"syn": "adverb(C1, E1) -> 'quietly'", "sem": lambda: Atom("quiet", C1, E1)},

It has its own rules:

    plan(keep_quiet(_, E1)) => goal(E1, not(hear(_, E2, E1))).
    quiet(_, E1) => plan(keep_quiet(_, E1)).

A question that mentions the manner asks for both reasons. To sneak is to walk quietly:

    {
        "syn": "verb(C1, E1) -> 'sneak' 'over'",
        "sem": lambda: Atom("walk_over", C1, E1).mod(Atom("quiet", C1, E1)),
    },

### Recurring goals

Use `whenever` for a recurring goal: a goal that keeps coming back. A lasting state that provides for such a goal is a _subsumption state_. These rules hold for any subsumption state:

    # someone wants a subsumption state because of what it provides
    goal(E1, have(C1, E1, E2)), provides(have(C1, E1, E2), G1) => goal(E1, whenever(G1)).
    # who loses what provided for a goal, needs something else for it
    goal(E1, whenever(G1)), provided(E1, G1, E2) => end(_, E2).

The deductions tell what a state provides, and what ends it:

    # provides(State, Goal)
    provides(have(_, E1, 'thermos'), drink(_, E1, E2)) :- hot(E2).
    provides(be_married(_, E1, _), have(_, E1, 'money')).

    # provided(Person, Goal, Other): this goal was provided for, as long as the other was there
    provided(E1, G1, E2) :- married_to(E1, E2), provides(be_married(_, E1, E2), G1).
    end(C1, E1) :- die(C1, E1).

### Failing

Use `fail` on the right-hand side for an event that tells that a goal wasn't reached:

    fail_course(_, E1, E2) => fail(pass(_, E1, E2)).

The rule applies if the story has a goal to pass, and a plan for it, or for a goal below it, has failed. Which plans fail is a [deduction](#write-the-deductions).

### Expected plans

Place an expected plan between a goal that enables it, and the goal it serves:

    # a gun makes it possible to threaten someone, in order to rob a place
    goal(E1, have(_, E1, 'gun')) => plan(threaten(_, E1, E3)) => goal(E1, rob(_, E1, E2)).

    # this can be a threat
    tell(_, E1, E2, C2), want(C2, E1, E3), money(E3) => plan(threaten(_, E1, E2)).

Don't add the rule `plan(threaten(...)) => goal(E1, rob(...))`. With it, John would be robbing the store even if he didn't have a gun.

If any plan will do, use `plan()`:

    goal(E1, be_in(_, E1, E2)) => plan() => goal(E1, rob(_, E1, E2)).

Don't name the threat here. That would create the expectation of a threat, just because John is in the store.

Use `->` for the first arrow if the plan is expected, but not enabled by the left-hand side. Being lost doesn't help to ask someone:

    lost(_, E1) -> plan(ask(C2, E1, E2, location(L1))) => goal(E1, know(C2, E1, location(L1))).

## Write the deductions

Some knowledge about plans is needed as ordinary deductions, in `deductions.pl`.

    # the effects of plans: these fulfill goals
    have(_, E1, E2) :- plan(obtain(_, E1, E2)).
    have(_, E2, E3) :- plan(comply(_, _, E2, E3)).

    # ways to perform an action: these answer "how?"
    go(_, E1) :- plan(walk_to(_, E1, _)).
    leave(_, E1) :- plan(walk_away(_, E1)).

    # words that are not in the story, but may be used in a question
    threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).
    crime(C1, E1) :- threaten(C1, E1, _).

    # themes: goals that need no explanation
    theme(be_at(_, _, _)).

    # with a condition: who has just enough money to buy something, wants to have it
    theme(have(_, E1, N1)) :- can_buy(_, E1, E2), resolve_noun(E2, N1).

    # plans that fail because of another plan
    fail(ask(_, E1, E2, E3)) :- plan(refuse(_, E2, E1, E3)).

    # the resources that plans need, whose resources these are, and what they are used for
    needs(watch(_, E1, E2), 'time', E1, E2).
    needs(write(_, E1, E2), 'time', E1, E2).

    # a shared resource
    needs(watch(_, _, E2), 'television', 'everyone', E2).

    # the resources that there is not enough of; the conditions may be told anywhere in the story
    short('time', E1) :- have(_, E1, E2), due(E2, 'next day').
    short('television', 'everyone').

    # allows for a question about what someone wanted, to be about a goal
    want(_, E1, C2) :- goal(E1, see(C2, E1, _)).
    watch(C1, E1, E2) :- goal(E1, see(C1, E1, E2)).

The predicates that are used here must be relations in the model, or be defined by a deduction. `theme`, `fail`, `needs` and `short` are optional.

A plan can fail before it's carried out, if it is expected. But it can only fail if it's clear whose plan it is. "Bill refused" doesn't tell whom he refused. The rules must connect this to the request, so mention all participants in the goal between them:

    goal(E2, keep(_, E2, E3, E1)) => ask(_, E1, E2, E3).
    plan(refuse(_, E2, E1, E3)) => goal(E2, keep(_, E2, E3, E1)).

## Answer questions

There are five predicates. Each has two arguments: the question and the result. They fail if there is no answer.

    intent_explanation(Question) :-
        resolve_anaphora(Question, Resolved, Unresolved),
        (
            explain(Resolved, Reasons),
            out('explanation', Reasons)
        ;
            out('unknown')
        ).

| Predicate           | Question                    | Result                                          |
| ------------------- | --------------------------- | ----------------------------------------------- |
| `explain`           | why?                        | a list of reasons, one for the event and one for its manner, like `[goal(...), goal(...)]`. Each is `goal(Person, [...])`; `fail([...])` for a goal that failed; or `conflict(...)` |
| `explain_choice`    | why did he decide to?       | a list with one reason. `fail([...], [...])`: the plan that failed, and the plan that made it fail; otherwise the reason that `explain` gives for the event |
| `find_consequences` | what were the consequences? | one of the four below                           |
| `find_prevented_goal` | what would have happened if not? | `goal(Person, [...])`: the goal that could have been reached |
| `find_plan`         | how?                        | a list of steps, like `[[walk_to(...)]]`        |

The results of `find_consequences`:

| Result                   | Meaning                                                  | Example                                                    |
| ------------------------ | -------------------------------------------------------- | ---------------------------------------------------------- |
| `enabled(State, Action)` | a goal was fulfilled, and this made a plan possible      | He had a weapon which enabled him to threaten the shopkeeper. |
| `fulfilled(State)`       | a goal was fulfilled                                     | He had some money.                                         |
| `caused(Goal, Action)`   | someone got a goal, and acted on it                      | The shopkeeper didn't want to get hurt so the shopkeeper gave him the money. |
| `caused(Goal)`           | someone got a goal                                       |                                                            |

### Ask for goals, plans and conflicts

`goal`, `plan` and `conflict` are ordinary relations of the model. So an application can ask for what the analyzer has found. After "John wanted money. He got a gun.":

    goal(E1, State)     John: to have a gun, to rob a place, to have money
    plan(Action)        John obtains a gun

A plan that is only expected, like the threat, is not found, because it hasn't happened. Goals that were reached or have failed are found as well, and their outcome isn't told.

## Write the answers

In the write grammar, use `=` (unification) to select a rule by the form of the result:

```python
{
    "syn": "consequence(Consequence) -> state(State) 'which' 'enabled' action(Action)",
    "if": "Consequence = enabled(State, Action)",
},
```

The answer to "how?" is a list of one or more steps, in the order of the story. Use `list_element` to write each step with the `plan` rules, and `list_combine` to connect them:

```python
{
    "syn": "method(Steps) -> plan(Steps)",
    "list_element": Variable("Steps"),
    "list_combine": lambda plans: " and ".join(plans),
},
{
    "syn": "plan(Plan) -> sub:desc(E1) 'got' 'a' 'gun'",
    "if": "Plan = obtain(Event, E1, 'gun')",
},
```

The answer to "why?" is a list of one or more reasons, and works the same way. To use a different sentence for some answers, place a rule for a certain reason above the general one:

```python
{
    "syn": "s() -> 'So' opportunity(State)+'.'",
    "if": "last_output('explanation', Reasons), Reasons = goal(E1, State), State = whenever(drink(C1, E1, E2))",
},
```

Use this only if there are no other reasons. The condition applies if one of the reasons matches, and the others are then left out.

## Tell the story

The story can also be retold by one of the people in it. The technique is described in [Telling a story](../techniques/telling-a-story.md). Read the request, and give the narrator as the argument of an atom:

```python
{
    "syn": "command() -> 'tell' 'the' 'story' 'from' obl:np(E1)+'\\'s' 'point' 'of' 'view'",
    "sem": lambda np: Atom("intent_tell_story", [Atom("narrate", E1).mod(np)]),
},
```

`tell_story` finds the steps of the story. It fails if the narrator has nothing to tell:

    intent_tell_story(Request) :-
        resolve_anaphora(Request, Resolved, Unresolved),
        (
            tell_story(Resolved, Narrator, Steps),
            out('story', Narrator, Steps)
        ;
            out('unknown')
        ).

People know what they take part in. Use the deduction `witness` (optional) for what else they know:

    # the owner sees who enters the store
    witness(E1, walk_to(_, _, E3)) :- owner(E1), liquor_store(E3).

Each step has the form `step(Relation, Content)`. The relation is one of `none`, `purpose`, `obstacle`, `solution`, `result`, `continuation` and `succession`. The content is one of these:

| Content              | Meaning                             |
| -------------------- | ----------------------------------- |
| `goal(Person, [...])` | the narrator had this goal         |
| `not(know(...))`     | the narrator didn't know this       |
| any other atom       | the content of a plan, like `decline(...)` |

The write grammar turns these into text. Every plan and goal that can be told needs a rule:

```python
{"syn": "step(Step) -> link(Link) content(Content)", "if": "Step = step(Link, Content)"},
{"syn": "link(Link) -> ', so'", "if": "equals(Link, 'purpose')"},
{"syn": "act(Act) -> sub:desc(E1) 'refused'", "if": "Act = decline(C1, E1, E2, E3)"},
```

The narrator is "I", and never "he". Tell this to `check_pronoun`:

    # in deductions.pl
    narrator(E1) :- last_output('story', E1, Steps).
    other(E1) :- not(narrator(E1)).

```python
{"syn": "desc(E1) -> 'I'", "if": "narrator(E1)"},
{"syn": "desc(E1) -> 'he'", "if": "check_pronoun(E1, E2, (male(E2), other(E2)))"},
```
