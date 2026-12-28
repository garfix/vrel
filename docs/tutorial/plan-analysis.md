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

When the threat is expected, the event becomes an action of that plan, the chain ends there, and the owner turns out to be the one who is threatened. Leave out the rule `plan(threaten(...)) => goal(rob(...))`: with it, John would be robbing the store even if he didn't have a gun.

The story doesn't use the word "threaten". To ask questions about it, deduce it from the plan:

    threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).

## Purpose and cause

The consequent of a rule explains the antecedent, and it can do so in two ways:

| Consequent | Explains | Example |
| --- | --- | --- |
| a `goal` or `plan` | the **purpose** (in order to) | John got a gun in order to rob the store |
| an event or state | the **cause** (because of) | the owner didn't want to get hurt, because John threatened them |

A purpose belongs to the same actor. A cause can be the action of another actor:

    goal(not(hurt(C1, E2))) => threaten(C2, E1, E2).
    plan(comply(C1, E1, E3, E4)) => goal(not(hurt(C2, E1))).
    give(C1, E1, E2, E3), money(E2) => plan(comply(C2, E1, E3, 'money')).

The owner gives the money to comply with the threat, in order not to get hurt. This goal is caused by John's threat. The cause can also be something the actor did. John left because he didn't want to get caught, and that is caused by his own threat, which is a crime:

    goal(not(caught(C1, E1))) => crime(C2, E1).
    plan(escape(C1, E1)) => goal(not(caught(C2, E1))).
    leave(C1, E1) => plan(escape(C2, E1)).

    crime(C1, E1) :- threaten(C1, E1, E2).

A state can be a cause as well: Willa wants to eat because she is hungry.

`explain` answers a "why" question with the second goal above the event, because the first one is usually obvious: John got a gun because he wanted to have a gun. If the first goal has a cause, that goal is the answer. A goal with a cause has no higher purpose, so the search stops there. Otherwise the owner would have given the money because John wanted to rob the store.

### Literature on purpose and cause

Robert Wilensky, *Understanding Goal-Based Stories* (PhD thesis, Yale University, 1978):

- A goal is explained by its instrumentality to a plan for another goal, or by a *theme*, such as hunger (p. 32). These are our purpose and cause.
- Not wanting to get hurt is a *preservation goal*. It is only active when there is a threat (p. 61). The threat may come from another character (p. 200), but also from the character's own plan (p. 131): a bank robber wears a mask in order not to be arrested (p. 155). The bank robber anticipates this goal. In our rules it only arises after the crime, as in Wilensky's robbery story: John wants to preserve his freedom "now that he has broken the law" (p. 23).
- The plan COMPLY fulfills a goal that is caused by another's plan THREATEN, by giving in to it (p. 200).

The difference: Wilensky gives such a goal both a *source*, the preservation theme, and an *initiator*, the threat (p. 201). We have a single cause. For the owner it is the initiator, and the theme is implicit in the rule. For Willa it is the theme, hunger. This is simpler, but the theme behind a preservation goal can't be asked for.

## Outcome

Each goal has an **outcome**. It is not known at first. When an event carries out a plan, the effects of this plan are compared to all goals, and the goals that match are _fulfilled_. The plan is stored with the outcome.

The effects of a plan are deductions:

    have(C1, E1, E2) :- plan(obtain(C2, E1, E2)).
    have(C1, E2, E3) :- plan(comply(C2, E1, E2, E3)).
    be_near(C1, E1, E2) :- plan(use_vehicle(C2, E1, E2)).

Note that they are the effects of a _plan_, not of an event or an object. The same event can be part of different plans, with different effects: a newspaper that is used to start a fire is gone, a newspaper that is read is not. So an event only has effects when its plan is understood.

The plan of one actor can fulfill the goal of another: John has money because the owner complied.

A goal that something is _not_ the case, like not getting hurt, is never fulfilled this way. That nothing is known about being hurt, doesn't mean that the plan prevented it.

## Consequences

`find_consequences` tells what an event led to. It follows the links in the opposite direction of `explain`, starting from the plan that the event is a part of. The result is one of these:

| Result | Meaning | Example |
| --- | --- | --- |
| `enabled(State, Action)` | the plan fulfilled a goal, and this enabled the plan or goal above it | John had a weapon, which enabled him to threaten the shopkeeper |
| `fulfilled(State)` | the plan fulfilled a goal, but it didn't enable anything (yet) | John had some money |
| `caused(Goal, Action)` | the event caused a goal, and someone acted on it | the shopkeeper didn't want to get hurt, so they gave John the money |
| `caused(Goal)` | the event caused a goal, but no one acted on it | |

A fulfilled goal comes first. If there are several results, the first one in the story is used: the threat also caused John's goal of not getting caught.

### Literature on outcomes

In Wilensky's thesis each goal has an outcome as well. In the robbery story, John's goal of having a gun succeeds when he gets it (p. 21), and his goal of having money succeeds when the owner complies (p. 23). At that point the owner's goal of preserving the money is abandoned (p. 23). We don't have abandoned and failed goals yet.

Wilensky also stores the consequences with the plan, not with the object (p. 238). The example of the newspaper is his.

## Who is who

When an event matches a rule and a known fact, the entities in both are stored as the same. In the story of the farmer, this is how the one who was predicted to be asked turns out to be the farmer.

But this is only possible if they _can_ be the same. "The owner gave John the money" is a way to comply with John's threat; "John gave the owner the money" is not, because the one who complies is the one who was threatened, and John can't be the owner. We use the rule for [clauses](../techniques/pronouns.md#clause) from reference resolution: two participants in one clause are different entities. John told the owner something, so they are different, and the prediction is rejected. The exception is a reflexive pronoun, as in "John saw himself": these participants are already known to be the same.

The participants of a clause are the ids in all atoms that have the same event as their first argument: `pull_over(C1, E1), to(C1, E2)`.

In the literature this rule is about pronouns. We also use it to restrict plan analysis. It can't tell the difference between people who never occur in the same clause.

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

- If `A => B` and `current_subject` matches `a`, and `b` was already established (in nodes), and their entities [can be the same](#who-is-who)
  - a link between `a` and `b` is created (see [purpose and cause](#purpose-and-cause)), and identities between `a` and `b` are created.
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

Nodes are added in the inference phase. The prediction phase only adds the two nodes that it links, if they don't exist yet: "John wanted money" becomes a node when the robbery is explained by it.

If no explanation is found, the nodes that were added for the event are removed again.

Whenever a node `n` is added, the system first checks if a node with the same atom already exists. If it does, the existing node is used. For plans, the extra match with each of the **potential plans** is attempted. In the latter case, ids don't need to match, and if a match is made, the ids are marked as **same**.
