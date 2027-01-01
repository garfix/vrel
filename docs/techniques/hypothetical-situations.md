# Hypothetical situations

> What utensils would be left on the counter after I made cookies?

Nobody has made cookies. To answer this question, people imagine that they make them, step by step, and then look at the counter in their imagination. The real counter stays as it is.

This page describes a technique that does the same. The question is from Scragg (1975), who wrote a system named LUIGI that answers questions about cooking.

## Rules

1. **Situation**. A situation is the difference with what is known: some facts are added, and some are removed. Everything else is as it is.
2. **Imagination**. What changes in a situation, doesn't change in reality.
3. **Same knowledge**. An action is described once. The same description is used to do it, to imagine it, and to tell how it is done.

## Situations

The facts that are stored tell what is the case. A situation tells what is different:

| Stored                  | Situation                        | True in the situation   |
| ----------------------- | -------------------------------- | ----------------------- |
| the fork is on the counter |                               | the fork is on the counter |
| the knife is in the drawer | removed: the knife is in the drawer |                      |
|                         | added: the knife is on the counter | the knife is on the counter |

To find out if something is true in a situation:

1. find the stored facts, and leave out the ones that are removed,
2. add the facts that are added.

General knowledge is not stored in the situation. That a dirty knife must be washed also holds for an imagined knife. So a rule that is applied in a situation, uses the facts of this situation.

If a fact is added that was removed before, it is no longer removed; and the other way around.

## Actions

An action is described by three kinds of knowledge:

| Knowledge | Example                                                        |
| --------- | -------------------------------------------------------------- |
| **steps** | to make cookies: put the bowl on the counter, mix the dough with the spoon, ... |
| what **ends** | if you put a thing somewhere, it is no longer where it was |
| what **starts** | if you put a thing somewhere, it is there; if you mix with a tool, the tool is dirty |

To perform an action:

1. perform its steps, in order,
2. remove the facts that end,
3. add the facts that start.

A step is an action itself, and can have steps of its own.

If this is done in reality, the stored facts change. If it's done in a situation, only the situation changes. The description of the action doesn't know the difference.

## Answering questions

**What would be the case after ...?** Start a situation without any differences. Perform the action in it. Then answer the question in this situation:

| Step                       | Added                                     | Removed                  |
| -------------------------- | ----------------------------------------- | ------------------------ |
| put the bowl on the counter | bowl on the counter                      | bowl in the cupboard     |
| mix the dough with the spoon | spoon dirty                             |                          |
| put the knife on the counter | knife on the counter                    | knife in the drawer      |
| cut the dough with the knife | knife dirty                             |                          |
| put the bowl in the sink   | bowl in the sink                          | bowl on the counter      |

What is left on the counter? The knife, and the fork that was there already. The bowl was on the counter too, but only for a while. This is why the steps must be performed: just looking for a step that places something on the counter would also find the bowl.

**What would happen during ...?** "What utensils would I get dirty if I made cookies?" is not about the end, but about the steps. A spoon that is washed afterwards did get dirty. So this question is answered by looking at each step, and at what it starts. It needs no situation.

**How do you ...?** The answer is the list of steps.

If it's not known how an action is done, or what it changes, there is no answer. It would be wrong to say that nothing changes.

## Situations within situations

A situation can be imagined within another one: "If I made cookies, what would happen if I then washed the knife?" The inner situation starts as a copy of the outer one. What changes in it, doesn't change the outer one.

## Limitations

- **Conditions.** It is not checked if an action is possible: the dough can be mixed without a bowl.
- **Unknown steps.** If the effects of a single step are not known, this step is skipped, and the answer doesn't tell that something is missing.
- **Derived facts.** Only remove facts that are stored. A fact that follows from others changes by itself when these change.
- **Identity.** That two things are the same can't be imagined.
- **Known actions only.** The question "what if ..." must be about a specific action. "Which action would leave the counter empty?" can't be answered this way; this needs a search for a plan.
- **No time.** Only the last situation is remembered, not the ones in between.

## Relation to the literature

**LUIGI**. Scragg (1975) observes that many questions about a process can be answered by examining the procedure for performing it. The procedure that simulates making a sandwich is also listed to tell how it's done, and examined to predict its results and side effects. He makes the same distinction between questions about the steps and about the end state (p. 437). For the latter, LUIGI must "simulate the simulation in a hypothetical world", in which it can manipulate objects while it remembers where the real ones are. He also suggests that people do something like this: to tell what you need for a cake, you may have to visualize making one (p. 437).

There are differences:

- In LUIGI, an action is a program in the language SOL, and another program examines it. Here, it's described by rules about steps and effects, so nothing needs to examine a program.
- LUIGI distinguishes conscious, semi-conscious and unconscious actions. Only the first two are mentioned when it tells how something is done, and a side effect is never conscious (p. 435-436). Here, effects are not steps, so they are not mentioned either.
- LUIGI can also use a recipe to explain the present. If the cheese isn't where it should be, it looks for an event that may have used it. We don't do this.

**STRIPS**. Fikes and Nilsson describe an action for a robot by an _add list_ and a _delete list_: the facts that become true, and the ones that are no longer guaranteed to be true. Everything else stays the same. These are our _starts_ and _ends_. They notice the problem of derived facts as well, and require that only primitive facts are deleted. In STRIPS an action also has a condition, and the aim is to find a series of actions that reaches a goal. We only perform the actions that are given. And we use steps, which STRIPS doesn't have.

**Hypothetical reasoning in logic**. Bonner (1988) discusses an extension of logic programming with rules of the form A ← (B ← C): A is true if adding C to the rules and facts would make B true. An example is: which students could graduate if they took one more course? Earlier work of this kind, like N-Prolog by Gabbay and Reyle (1984), is mentioned in this paper. Here, the assumption is not a fact but an action, which can also remove facts. And Bonner's question asks for a course that would be enough, whereas we can only try out a given one.

## References

- Bonner, A. J. (1988). [A Logic for Hypothetical Reasoning](https://cdn.aaai.org/AAAI/1988/AAAI88-085.pdf). _Proceedings of AAAI-88_, 480-484.
- Fikes, R. E. and Nilsson, N. J. (1971). [STRIPS: A New Approach to the Application of Theorem Proving to Problem Solving](https://ijcai.org/proceedings/1971/63). _Artificial Intelligence_ 2, 189-208.
- Scragg, G. W. (1975). [Answering Process Questions](https://ijcai.org/Proceedings/75/Papers/065.pdf). _Proceedings of the 4th International Joint Conference on Artificial Intelligence_, 435-442.
