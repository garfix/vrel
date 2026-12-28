# Pronouns

> John was lost. He pulled over to a farmer. He asked him where he was.

A reader has no trouble finding out who "he" and "him" are, although both could be John or the farmer. This page describes a technique that finds the **referent** of a third person pronoun: the entity that it refers to. The same technique decides when a pronoun can be written.

It uses syntax, the features of entities, and the history of the dialog. It does not use knowledge of the world.

## Rules

1. **Saliency**. Each mention of an entity makes it more salient. This effect halves with each new sentence.
2. **Features**. A pronoun can only refer to an entity that has the features of the pronoun.
3. **Clause**. A pronoun can't be the same entity as another participant in its clause. A reflexive pronoun must be.
4. **Choice**. A pronoun refers to the most salient candidate. If there is no single most salient candidate, it is ambiguous and remains unresolved.
5. **Writing**. A pronoun can be written only if a reader would resolve it to the intended entity.

## Saliency

Saliency tells how prominent an entity is at this point in the dialog. It is calculated from the **mentions** of the entity. A mention is a pair: the sentence, and the syntactic function that the entity has in it. Each function has a weight:

| Function               | Weight |
| ---------------------- | ------ |
| subject                | 3      |
| object                 | 2      |
| indirect object        | 1      |
| oblique                | 1      |

An **oblique** is a participant that is introduced by a preposition: "John pulled over **to a farmer**".

These are _syntactic_ functions: they follow the form of the sentence, not its meaning. In the passive sentence "John was seen **by Bill**", John is the subject, although it is Bill who sees. Bill is an oblique. So if the next sentence starts with "he", it is John.

The saliency is the sum over all _different_ mentions of

    weight / 2 ^ (number of sentences since the mention)

This is the salience measure of Lappin and Leass (1994), who halve all weights at each new sentence, with simplified weights.

Mentions of more than four sentences ago are forgotten.

- It makes no difference if the entity is mentioned by a name, a description, or a pronoun.
- Since only different mentions count, an entity that is the subject of two clauses in the same sentence counts as a subject once. A long sentence therefore does not weigh more than a short one.
- When two entities turn out to be the same, their mentions are combined. The saliency follows from that.

The exact weights are not important, but their order is.

An entity that is mentioned in many sentences becomes more salient than one that is mentioned once. This keeps the topic of a story in focus:

> John was lost. He was hungry. He was tired. Bill saw him. **He** ...

At the last sentence the saliency of John is 3/16 + 3/8 + 3/4 + 2/2 = 2.3, and that of Bill is 3/2 = 1.5. "He" is John, even though Bill was the last subject.

## Features

"He" requires a male person, "she" a female person. The candidate must be _known_ to have these features. They may be known as a fact ("John is male") or by deduction ("this farmer is male").

## Clause

A clause consists of a verb and its **participants**: the entities that have a syntactic function in it. If two participants in a clause are the same entity, English uses a reflexive pronoun: "John saw himself". If the pronoun is not reflexive, they are therefore different entities.

A nested clause is a clause of its own, with its own participants.

| Sentence                                | The pronoun can't be | because                                                |
| --------------------------------------- | -------------------- | ------------------------------------------------------ |
| John saw **him**.                       | John                 | both are participants of "saw"                         |
| John introduced Bill to **him**.        | John, Bill           | all three are participants of "introduced"             |
| **He** called John.                     | John                 | the order does not matter                              |
| John was seen by **him**.               | John                 | the subject is a participant, also in a passive clause |
| John said that **he** was lost.         | -                    | "he" is a participant of "was", John is not            |
| John got into **his** car.              | -                    | the car is a participant, "his" is only a part of it   |

### Reflexive pronouns

For "himself" and "herself" the rule is reversed: the referent _must_ be another participant in the clause.

| Sentence                                   | Candidates | because                                                       |
| ------------------------------------------ | ---------- | ------------------------------------------------------------- |
| John saw **himself**.                      | John       | John is the other participant of "saw"                        |
| John said that Bill saw **himself**.       | Bill       | John is not a participant of "saw"                            |
| John asked Bill to help **himself**.       | Bill       | Bill is the implied subject of "to help" (see below)          |
| John expected **himself** to win.          | John       | "himself" is the object of "expected"                         |
| John saw a picture of **himself**.         | John       | "himself" is a part of a participant, but the rule still holds |
| John introduced Bill to **himself**.       | John, Bill | the most salient one is chosen                                |

Only the candidates are different. The features and the choice work the same for all pronouns.

### Implied subjects

The subject of a clause is not always expressed:

> John asked Bill to help **him**.

Bill is the object of "asked", and also the understood subject of "to help". He is a participant in both clauses. So "him" can't be Bill, but it can be John, who is not a participant of "to help".

An implied subject is a participant, but it is not a mention: it does not make the entity more salient.

Which entity is the implied subject depends on the verb. In "John promised Bill to help **him**" it is John, and "him" can be Bill. This knowledge is part of the grammar.

A pronoun may also be in this position. In "John expected **him** to win", "him" is the object of "expected" and the implied subject of "to win". Since it is a participant in the outer clause, it can't be John.

## The algorithm

Reading a sentence, for each clause, starting with the outermost one:

1. Make a list of all participants, including the implied subject, if there is one.
2. Go through the phrases of the clause from left to right.
   - If the phrase is a pronoun, find its referent.
   - If the phrase has a syntactic function, add the mention to its entity.
   - If the phrase is or contains a clause, process that clause by the same algorithm.

Finding the referent of a pronoun:

1. The candidates are the entities with a saliency greater than 0.
2. Remove the candidates that don't have the required features.
3. Apply the clause rule:
   - If the pronoun is reflexive, keep only the other participants of the clause.
   - Otherwise, if the pronoun has a syntactic function, remove the other participants of the clause.
4. If one candidate is more salient than all others, it is the referent. Otherwise the pronoun remains unresolved.

An unresolved pronoun is not an error. Another technique, that does use knowledge of the world, may resolve it later. The system may also ask the user.

## Writing

To decide if a pronoun can be written for an entity, find the referent of the pronoun at that place in the sentence, using the same algorithm. If the result is the intended entity, the pronoun can be used. Otherwise, write a name or a description.

The phrases that are already written count as mentions, because the reader has seen them. In "John saw **himself**", John may be mentioned for the first time.

Reading and writing thus share one technique. An improvement of the reader automatically improves the writer.

## Example

> John was lost. He pulled over to a farmer. He asked him where he was.

| Pronoun      | Candidates, with their saliency | Removed                            | Referent   |
| ------------ | ------------------------------- | ---------------------------------- | ---------- |
| **He** pulled over | John 1.5                  |                                    | John       |
| **He** asked | John 2.25, the farmer 0.5       |                                    | John       |
| asked **him** | John 5.25, the farmer 0.5      | John: participant of "asked"       | the farmer |
| **he** was   | John 5.25, the farmer 2.5       |                                    | John       |

This requires that John and the farmer are known to be male.

## Relation to other work

**Lappin and Leass (1994)** is the closest relative. Their algorithm also sums weights that are based on syntactic functions, halves them with each sentence, counts each factor once per sentence, and treats all mentions of an entity as one class. The clause rule is a simplification of the first conditions of their syntactic filter. Differences:

- They use seven factors, among which a bonus for the current sentence. We use only the syntactic function.
- They give a bonus to candidates with the same function as the pronoun, and a penalty to candidates that follow the pronoun.
- They remove candidates whose features are _incompatible_ with the pronoun. We require that the features are known.
- They rank the functions for reflexive pronouns: subject > agent > object > indirect object and other complements with a preposition. The agent is the by-phrase of a passive clause. The referent must have a higher function than the pronoun. We allow any other participant, and choose the most salient one. So in "John left. Mary introduced **himself** to John" we resolve "himself" to John, while they find no referent. Such sentences are rare. This ranking is separate from their salience weights, in which the agent has no weight of its own.
- If two candidates are equally salient, they choose the closest one. They always need an answer; we prefer no answer over a guess.

They found the values of the weights to be arbitrary; it is the relation between them that counts.

**Centering Theory** (Grosz, Joshi and Weinstein, 1995) describes how the focus of attention moves through a text. It ranks entities in the same order: subject, object, others. It looks only at the previous sentence, while saliency looks further back. Their Rule 1 says that if anything in a sentence is written as a pronoun, the center of attention must be as well. Our writing rule does not guarantee this.

**Binding theory** (Chomsky, 1981) is the origin of the clause rule. Principle B states that a pronoun must be free in its governing category, which is roughly its clause. Principle A states the opposite for reflexive pronouns: they must be bound in that category. Our clause rule combines both. The implied subject is known there as PRO, and the theory that determines who it is as control theory.

**Hobbs (1978)** resolves pronouns without saliency, by searching the parse trees of the current and previous sentences in a fixed order.

## Limitations

- **Emphasis** is not covered: "John **himself** opened the door". Here the pronoun is not a participant, and not a part of one.
- **Reflexive pronouns and features**: in "Kim saw **herself**" the pronoun remains unresolved if Kim is not known to be female, although Kim is the only candidate.
- **Writing "He saw himself"** is not possible. "He" can't be used, because the entity is also another participant in the clause. The result is "John saw himself".
- **Forward references** are not covered: "When **he** arrived, John was tired".
- **Prepositions of place** are an exception to the clause rule: in "John saw a snake near **him**", "him" can be John.
- **Plurals** and **"it"** are not covered. "It" does not always refer to an entity: "it is raining".
- **Knowledge of the world** is not used. In "John hit Bill. He fell.", "he" is resolved to John.
- **The system's own sentences** don't count as mentions once they are finished.

## References

- Chomsky, N. (1981). _Lectures on Government and Binding_. Foris. For an introduction, see [chapter 15](https://ling.upenn.edu/~beatrice/syntax-textbook/ch15.html) of Santorini and Kroch, _The syntax of natural language_.
- Grosz, B., Joshi, A. and Weinstein, S. (1995). [Centering: A Framework for Modeling the Local Coherence of Discourse](https://aclanthology.org/J95-2003/). _Computational Linguistics_ 21(2), 203-225.
- Hobbs, J. (1978). Resolving Pronoun References. _Lingua_ 44, 311-338.
- Lappin, S. and Leass, H. (1994). [An Algorithm for Pronominal Anaphora Resolution](https://aclanthology.org/J94-4002/). _Computational Linguistics_ 20(4), 535-561.
