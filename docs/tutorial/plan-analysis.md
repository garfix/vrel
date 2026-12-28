Plan analysis rules are like this

    plan(ask(C1, E1, E2, F1)) => goal(know(C2, E1, F1)).
    ask(C1, E1, E2, F1) => plan(ask(C1, E1, E2, F1)).

and this

    lost(C1, E1) => plan(ask(C2, E1, E2, location(L1))) => goal(know(C2, E1, location(L1))).

The first ones have an antecedent and consequent, the latter has an antecedent, a plan, and a consequent.

The plan is potential, and will later be formed into a list of multiple plans.

A chain of rules should end in something that is known. "John wanted money" is not explained by anything else; it is what the robbery is explained by. So it is the consequent of a rule, not the antecedent:

    goal(have(C1, E1, 'money')) => want(C2, E1, E2), money(E2).

Only then are the goals and plans in the chain remembered, so that the next event can be linked to them. In "He got a gun and walked into the liquor store", the walking is part of the same robbery as the gun.

If a chain reaches a plan that is expected but not yet executed, it may end at the goal of that plan. It only does so if no rule explains this goal; otherwise the chain continues.

## Expected plans

Some events only have a meaning because something is expected. "He told the owner he wanted some money" is a threat when the speaker is about to rob the store, and just a remark when they are not. Two rules express this. The first one creates the expectation: a gun makes it possible to threaten someone, in order to rob a place.

    goal(have(C1, E1, 'gun')) => plan(threaten(C2, E1, E3)) => goal(rob(C4, E1, E2)).

The second one tells how the event can be interpreted:

    tell(C1, E1, E2, C2), want(C2, E1, E3), money(E3) => plan(threaten(C3, E1, E2)).

When the threat is expected, the event becomes an action of that plan, and the owner turns out to be the one who is threatened. Leave out the rule `plan(threaten(...)) => goal(rob(...))`: with it, John would be robbing the store even if he didn't have a gun.

The story doesn't use the word "threaten". To ask questions about it, deduce it from the plan:

    threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).

## Events

A sentence may describe several events: "He got a gun **and** walked into the liquor store". `analyze_plans` receives a list of events, and analyzes them one by one, from left to right.

## Two phases

For each new `current_subject` 2 ways are tried to create new connections: prediction and inference. Prediction is tried first, and when it succeeds, the plan analysis succeeds. If not, inference is tried.

Note: prediction must be tried before inference, and when prediction succeeds, inference should not be tried. Prediction, when succeeding inferece, would always match, and it would think that the latest node was predicted, while in fact it would just have been created by the inference.

Definitions

- `A => B`: the rule with antecedent `A` and consequent `B`
- `a -> b`: `a` has parent `b`

## Prediction

When an atom is named `a` in the context of a rule `A => B`, this signifies that `a` matches `A`.

- If `A => B` and `current_subject` matches `a`, and `b` was already established (in nodes)
  - a link between `a` and `b` is created, and identities between `a` and `b` are created.
- If `A => Plan(s) => B` and `current_subject` matches `a`, and `plan -> b` was already established (in nodes)
  - a link between `a` and `plan` is created
  - identities between `a` and `b` and `plan` are created.
  - If `plan` was empty, it will **stay empty**, but the variables of potential plans will bound.

## Inference

In an inference step a `current_subject` is an atom being processed, and matched against an antecedent. When it matches, the consequent is instantiated and added to the nodes list.

- If `A => B` and `current_subject` matches `a`, a node `b` is added
- If `A => Plan(s) => B` and `current_subject` matches `a`
  - `b` is added
  - an empty plan `p` is added, which contains an instantiated potential atom

## Adding nodes

Nodes are only added in the inference phase.

Whenever a node `n` is added, the system first checks if a node with the same atom already exists. If it does, the existing node is used. For plans, the extra match with each of the **potential plans** is attempted. In the latter case, ids don't need to match, and if a match is made, the ids are marked as **same**.
