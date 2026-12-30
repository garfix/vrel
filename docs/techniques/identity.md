# Identity

> Mary wanted to watch a movie. She walked over to the theater.

"Mary" and "she" are two phrases for one person. When the system reads a phrase, it doesn't know yet who it refers to. So each phrase gets an **id** of its own, and the facts of the sentence are stored with these ids. That Mary and "she" are the same person is found out later: by [resolving the pronoun](pronouns.md), or by [analyzing the plans](plan-analysis.md) of the people in the story.

This page describes how to reason with facts about one entity, that are stored under different ids.

## Rules

1. **Identity is a fact**. `same_as(Id1, Id2)` says that two ids stand for the same entity. The other facts are not changed.
2. **Same entity**. All ids that are linked by `same_as`, directly or via other ids, stand for the same entity.
3. **Comparison**. Two ids are equal if they stand for the same entity.

## An example

The first sentence is stored with the id `mary`, the second one with `she`:

    goal(mary, watch(mary, movie))
    walk_over(she, theater)

Once it is known who "she" is, this is added:

    same_as(mary, she)

Now the system can answer the question "Who walked over to the theater to watch a movie?":

    walk_over(X, theater), goal(X, watch(X, movie))

The first atom binds `X` to `she`. The second atom then becomes `goal(she, watch(she, movie))`. The stored fact is about `mary`, but these are the same entity, so the fact matches.

## Comparison

A question is matched to a fact by **unification**. It compares two terms, and finds the values of the variables that make them equal. It takes them apart until only variables, words, numbers and ids are left. So there is just one place where ids are compared, and that is where rule 3 applies. This makes it work everywhere:

| Case                                      | Question                 | Fact                      |
| ----------------------------------------- | ------------------------ | ------------------------- |
| an argument                               | `own(she, X)`            | `own(mary, bicycle)`      |
| an atom inside another one                | `plan(watch(she, X))`    | `plan(watch(mary, movie))` |
| a variable that occurs twice              | `like(X, X)`             | `like(mary, she)`         |
| the head of a rule                        | `hungry(she)`            | `hungry(mary) :- ...`     |

The same comparison answers the question if two entities are equal, or different.

A variable is bound to the id in the fact. It doesn't matter which id of the entity this is, because any comparison that follows gives the same result.

## Databases

A database compares ids by itself, and it only knows its own. It can't be told about the identities in a dialog. So the question is asked once for each id of the entity, and the results are combined. If there are several entities in the question, all combinations are tried:

    age(mary, X)
    age(she, X)

This is only done at the database itself. The rules that lead to this question are not repeated.

## Other ways

There are two well-known alternatives.

**Try all ids everywhere**. Not just the questions to a database, but each step of the reasoning is repeated for each id. This library used to work this way. If a person has 10 ids, a rule is tried 10 times, and each atom in its body is tried 10 times again. And the ids inside other atoms are easily forgotten.

**One id per entity**. Choose one of the ids as the representative of the entity, and replace the others by it. Comparing ids is then trivial. But an identity is often discovered when the facts have been stored already, and many things have used the old ids: facts, plans, goals, and the mentions in the dialog. All of these need to be rewritten. It also hides how an entity was mentioned.

## Limitations

- **Counting**. If the same fact is stored under two ids of an entity, a question finds it twice. "How many people walked over?" may count Mary and "she" as two people.
- **Mistakes**. An identity can't be taken back. This is why plan analysis chooses a reading of a sentence before it stores the identities.
- **Beliefs**. Identity is treated as something that everyone knows. If the masked man is John, then "Mary wants to catch the masked man" becomes the same as "Mary wants to catch John", even if Mary has no idea. See below.

## Relation to the literature

**Identity**. The rules rely on Leibniz's law: if two things are identical, then what is true of one is true of the other ([Identity](https://plato.stanford.edu/entries/identity/)). So a fact about `mary` can be used for `she`.

**Beliefs**. It is an old problem that this doesn't seem to hold for what people believe, want or know. Lois Lane believes that Superman is strong, but not that Clark Kent is strong, although they are the same person. Frege (1892) described this problem, and there is no agreement about the solution ([Propositional Attitude Reports](https://plato.stanford.edu/entries/prop-attitude-reports/)). This technique ignores it: identity also applies inside `goal` and `plan`. In the stories so far this is what is needed, because the people in them know who they are dealing with.

**Unification**. Plotkin (1972) proposed to build knowledge about equality into unification, instead of adding rules for it that lead the reasoning astray. Baader and Schulz give an introduction. This technique uses the idea for the simplest case: which names are equal. Their work is about equal _expressions_, like `a + b` and `b + a`. These may be unified in many different ways, sometimes infinitely many. That doesn't happen here.

**Representatives**. In the semantic web, `owl:sameAs` says that two names stand for the same thing. Motik et al. (2015) show how the number of derivations explodes when each name is tried, and choose one representative for each set of names. In their system the rules must be rewritten as well as the facts. They reason over large sets of data, and derive all facts in advance, so it pays off to do this. A dialog has few facts, and new identities are discovered all the time. They also show that counting needs special care.

## References

- Baader, F. and Schulz, K. (1997). [Unification Theory - An Introduction](https://lat.inf.tu-dresden.de/research/reports/1997/CIS-97-103.pdf). CIS-Bericht 97-103, University of Munich.
- Frege, G. (1892). Über Sinn und Bedeutung. Translated as "Sense and reference", _The Philosophical Review_ 57 (1948), 209-230.
- Motik, B., Nenov, Y., Piro, R. and Horrocks, I. (2015). [Handling owl:sameAs via Rewriting](https://arxiv.org/abs/1411.3622). _Proceedings of the AAAI Conference on Artificial Intelligence_ 29, 231-237.
- Plotkin, G. (1972). Building-in equational theories. _Machine Intelligence_ 7, 73-90.
