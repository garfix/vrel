# Pronouns and definite descriptions

> John was lost. He pulled over to a farmer. He asked him where he was.

A reader has no trouble finding out who "he" and "him" are, although both could be John or the farmer. This page describes a technique that finds the **referent** of a third person pronoun: the entity that it refers to. The same technique decides when a pronoun can be written.

A **definite description**, like "the farmer", works the same way. It also describes an entity that the reader can find; a pronoun just says less about it.

The technique uses syntax, the features of entities, and the history of the dialog. It does not reason about what is likely to happen in the world. For stories, it can leave the choice to a technique that does; see [Readings](#readings).

## Rules

1. **Saliency**. Each mention of an entity makes it more salient. This effect halves with each new sentence.
2. **Features**. A pronoun or description can only refer to an entity that has its features. These are the meaning of the phrase itself.
3. **Clause**. A pronoun or description can't be the same entity as another participant in its clause. A reflexive pronoun must be.
4. **Choice**. The referent is the most salient candidate. If there is no single most salient candidate, the phrase remains unresolved. A pronoun needs a candidate that was mentioned recently; a description does not.
5. **Substitution**. The phrase is replaced by its referent, before the sentence is executed.
6. **Readings**. In a story, the other candidates remain possible. The events may show that one of them is meant.
7. **Writing**. A pronoun can be written only if a reader would resolve it to the intended entity.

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

Mentions of more than four sentences ago are forgotten. An entity without mentions has saliency 0.

- It makes no difference if the entity is mentioned by a name, a description, or a pronoun.
- It makes no difference who mentions the entity. The sentences of the system count like those of the user.
- A sentence without mentions, like "OK", doesn't count as a sentence. It does not make entities less salient.
- Since only different mentions count, an entity that is the subject of two clauses in the same sentence counts as a subject once. A long sentence therefore does not weigh more than a short one.
- When two entities turn out to be the same, their mentions are combined. The saliency follows from that.

The exact weights are not important, but their order is.

An entity that is mentioned in many sentences becomes more salient than one that is mentioned once. This keeps the topic of a story in focus:

> John was lost. He was hungry. He was tired. Bill saw him. **He** ...

At the last sentence the saliency of John is 3/16 + 3/8 + 3/4 + 2/2 = 2.3, and that of Bill is 3/2 = 1.5. "He" is John, even though Bill was the last subject.

An answer is a sentence of its own. So what is mentioned in the answer is more recent than what is mentioned in the question:

> Is a block narrower than the green one? - Yes, the red cube. - Is **it** supported?

A short answer leaves out most of the sentence, but its phrases still have a syntactic function: the one they have in the full sentence. "The red cube" is the subject of "the red cube is narrower than the green one".

## Features

"He" requires a male person, "she" a female person. The candidate must be _known_ to have these features. They may be known as a fact ("John is male") or by deduction ("this farmer is male").

## Definite descriptions

The features of a definite description are all that the phrase says about the entity, including its modifiers:

| Phrase                          | Features                                               |
| ------------------------------- | ------------------------------------------------------ |
| he                              | male(E1)                                               |
| the farmer                      | farmer(E1)                                             |
| the block in the box            | block(E1), in(E1, E2), box(E2)                         |

Since this says more than a pronoun, the referent need not have been mentioned. The candidates are all _known_ entities that have the features, from the dialog and from the domain. The choice is the same as for pronouns: the most salient one. In a world with a big red block, a small red block, and two pyramids:

| Sentence                                     | Candidates                       | Referent         |
| -------------------------------------------- | -------------------------------- | ---------------- |
| Grasp **the big red block**.                 | one, never mentioned             | that block       |
| Grasp the blue pyramid. Grasp **the pyramid**. | two, one of them just mentioned | the blue pyramid |
| Grasp **the pyramid**.                       | two, both with saliency 0        | none: ambiguous  |
| John walked into **the store**.              | none                             | none: a new entity |

### Pronouns in a description

> Bill has a bicycle. John walked over to Bill, because he wanted to get **his** bicycle.

John is more salient than Bill, but "his" is Bill. The reader looks for the referent of the whole phrase, "his bicycle", and Bill is the only one who is known to have a bicycle.

So if a pronoun is a part of a description, the candidates for which the whole description fits something that is known, are preferred. In "his bicycle" these are the persons x for which male(x), bicycle(E1), of(E1, x) holds. Saliency chooses between them. If there are none, it chooses between all candidates, as usual: in "John got into **his** car" we may not have known that John has a car.

This is a preference, not a requirement. In a story, the other candidates are used in the next [readings](#readings).

Saliency by itself can't explain this example. One could say that Bill became more salient, since the sentence before was about walking over to him. But then "**he** wanted" would be Bill as well, and using "he" for John makes John even more salient. And compare "he wanted to **sell** his bicycle", where "his" is John: the persons are just as salient as before.

### References in a description

A description may contain another reference. In "the block in **the box**", the box is resolved first. The block must be in that box.

In a story, a description without a candidate introduces a new entity, just like "a store" does.

## Substitution

In the meaning of a sentence, each entity is a variable. When the referent of a phrase has been found, it replaces the variable of that phrase. There are two kinds of referents:

| Sentence                                        | Referent of the phrase     | Meaning                              |
| ----------------------------------------------- | -------------------------- | ------------------------------------ |
| Grasp the blue pyramid. Grasp **the pyramid**.  | a known entity: its id     | grasp(blue-pyramid)                  |
| Find a block and put **it** into the box.       | an entity in the same sentence: its variable | block(E1), find(E1), put_into(E1, box) |

In the second sentence, it is not known which block will be found. But it is known that "it" is the same as "a block". By using the same variable, they become the same block when the sentence is executed.

**Features.** In a question or command, "a block" is not a known entity. All we know is its description. It has a feature if all known entities with that description have it. "It" can be a block, because every known block is a thing. "He" can't be "a person", if some persons are not known to be male.

**Dependent descriptions.** In "Find a block and grasp the thing that supports **it**", only "it" is replaced. "The thing that supports it" is different for each block, so it can't be resolved beforehand. Its description just becomes a part of the meaning: block(E1), support(E2, E1), grasp(E2).

## Unresolved references

A reference may have no candidates, or several that are equally salient. The technique then doesn't choose. It returns the meaning of the sentence, together with a list of the unresolved references and their candidates. What to do with them depends on the kind of sentence:

|                     | No candidates                               | Several candidates                       |
| ------------------- | ------------------------------------------- | ---------------------------------------- |
| Question or command | say so: "I don't know what you mean by 'it'" | ask: "I don't understand which one you mean" |
| Story               | a description introduces a new entity       | leave it; it may become clear later      |

A question or command should not be executed as long as it has unresolved references. In "grasp **it**", the only thing that is left of "it" is that it is a thing. The command would mean: grasp anything.

A dependent description, like "the thing that supports it", is not in the list.

## Readings

> John wanted Bill's bicycle. He walked over to Bill and asked him if **he** would give it to **him**.

Bill would give the bicycle to John. But John is the most salient one, so by the rules above "he" would be John, who offers the bicycle to Bill. Nothing in the form of the sentence is wrong with that. It is John's goal that tells who is meant.

A **reading** of a sentence is one choice of a referent for each of its references. This technique lists the readings; [plan analysis](plan-analysis.md#readings) chooses the first one that it can explain. The last sentence has two:

| Reading | "he" | "him" |
| ------- | ---- | ----- |
| 1       | John | Bill  |
| 2       | Bill | John  |

The features and the clause rule apply within each reading. "He" and "him" are participants of the same clause, so there is no reading in which both are John.

The first reading takes the most salient candidate for each reference. This is the reading that is used if no other knowledge is available. In the next readings the last reference is varied first, and then the one before it: the order of a depth-first search. A choice for one reference may change the candidates of the ones after it, so these are determined again.

If several candidates are equally salient, the first reading leaves the reference unresolved. Each of the candidates has a reading of its own.

A question or command has only the first reading. If it is unclear, the system can ask what is meant.

## Clause

A clause consists of a verb and its **participants**: the entities that have a syntactic function in it. If two participants in a clause are the same entity, English uses a reflexive pronoun: "John saw himself". If the pronoun is not reflexive, they are therefore different entities.

A nested clause is a clause of its own, with its own participants. A command is a clause as well: its subject is the understood "you". So in "grasp a block and put **it** into the box", "it" can be the block.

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
   - If the phrase is a pronoun or a definite description, find its referent.
   - If the phrase has a syntactic function, add the mention to its entity.
   - If the phrase is or contains a clause, process that clause by the same algorithm.

Finding the referent of a pronoun or description:

1. Resolve the references inside the phrase.
2. The candidates are the entities that have the features of the phrase. For a pronoun, only those with a saliency greater than 0.
3. Apply the clause rule:
   - If the pronoun is reflexive, keep only the other participants of the clause.
   - Otherwise, if the phrase has a syntactic function, remove the other participants of the clause.
4. If the phrase is a pronoun in a description, and this description fits something known for some of the candidates, prefer these.
5. If one candidate is more salient than all others, it is the referent. Otherwise, add the phrase and its candidates to the unresolved references.
6. Replace the variable of the phrase by the referent.

A description that contains a reference to another entity in the same sentence is not resolved.

To find the next reading of a sentence, start again from the state before the sentence, make the same choices up to the last reference that has another candidate, and take that candidate in step 5. The candidates are ordered by saliency. For a pronoun in a description, the ones for which the description fits come first, followed by the others.

An unresolved pronoun is not an error. Plan analysis may resolve it later. The system may also ask the user.

## Writing

To decide if a pronoun can be written for an entity, find the referent of the pronoun at that place in the sentence, using the same algorithm. If the result is the intended entity, the pronoun can be used. Otherwise, write a name or a description.

For a pronoun in a description, the reader uses the whole description. So "his bicycle" can be written for Bill's bicycle if Bill is the most salient male person _who owns a bicycle_. If John is more salient and owns one too, it must be "Bill's bicycle".

### Answers

> John told the cop that he would give him the tickets. The cop was a football fan. He took the tickets. - Why did John offer the cop the tickets? - Because **he** was afraid to lose his license.

The last sentences of the story are about the cop, but the question is about John. An answer continues its question: whoever reads the answer has just asked it. So only the mentions in the question and in the answer itself count for the saliency. "He" is John, the subject of the question.

Someone who isn't mentioned there gets no pronoun, even if there is no one else that it could be:

> What would have happened if Mary hadn't wanted to watch the ballet? - **John** would have been able to watch the football game.

The question is about Mary. "He" would make the reader search the story for a man.

Without this rule, the answer would depend on how long ago the story was told. Asking the same question twice would give two different answers.

### Mentions

The phrases that are already written count as mentions, because the reader has seen them. In "John saw **himself**", John may be mentioned for the first time.

Apart from the rule for answers, reading and writing thus share one technique. An improvement of the reader automatically improves the writer.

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

**Wilensky (1978)** resolves pronouns without any rules for them (section 13.6). In his program PAM, "he" matches every person that it _could_ be, and the plan that fits the event determines who it is. He suggests that there may be no separate problem of reference. We share the idea that the explanation of the story decides. But we keep the rules for pronouns, to exclude impossible readings, to try the most likely one first, and to have an answer when no plan fits.

**Centering Theory** (Grosz, Joshi and Weinstein, 1995) describes how the focus of attention moves through a text. It ranks entities in the same order: subject, object, others. It looks only at the previous sentence, while saliency looks further back. Only in an answer do we look at the previous sentence alone, because that is the question. Their Rule 1 says that if anything in a sentence is written as a pronoun, the center of attention must be as well. Our writing rule does not guarantee this.

**Grosz and Sidner (1986)** describe the attentional state of a discourse, which records what is salient at each point. It belongs to the discourse, not to one of the speakers. In the same way, we keep a single history of mentions for the user and the system.

**Merchant (2004)** analyzes a short answer as a full sentence, of which the rest is not pronounced. This is why its phrases have a syntactic function.

**Binding theory** (Chomsky, 1981) is the origin of the clause rule. Principle B states that a pronoun must be free in its governing category, which is roughly its clause. Principle A states the opposite for reflexive pronouns: they must be bound in that category. Our clause rule combines both. The implied subject is known there as PRO, and the theory that determines who it is as control theory.

**Hobbs (1978)** resolves pronouns without saliency, by searching the parse trees of the current and previous sentences in a fixed order.

**Lewis (1979)** is the origin of the rule for definite descriptions: "the F" is not the only F, as **Russell (1905)** has it, but the most salient one. Our rule includes Russell's as a special case: if nothing is salient, there must be only one. Lewis also describes how a hearer accepts a new entity that is introduced as if it was known, and calls it accommodation.

**Heim (1982)** states that a definite phrase refers to a familiar entity, and an indefinite phrase introduces a new one. We add that the known entities of the domain are familiar, even if they have not been mentioned.

**Kamp (1981)** is the origin of the substitution, together with Heim. In his Discourse Representation Theory, an indefinite phrase introduces a variable (a discourse referent), and a pronoun is equated with such a variable. The theory also tells which variables are accessible to a pronoun. We don't have that yet; see the limitations.

**Reinhart (1983)** distinguishes coreference, where two phrases refer to the same entity, from bound anaphora, where the pronoun is a variable. These correspond to the two kinds of referents in our substitution, although she draws the line by syntax, and we by what is known.

**Ariel (1990)** relates the form of a phrase to the accessibility of its referent: a pronoun is for an entity that is highly accessible, a description for one that is less so. We reduce this to a single difference: a pronoun requires a recent mention.

**Vieira and Poesio (2000)** describe a rule-based system for definite descriptions in newspaper text. In their corpus, about half of these introduce a new entity.

## Limitations

- **Every sentence of the system is taken to be an answer.** If the system asked a question or told a story, its pronouns would need the whole dialog.
- **A pronoun in a question** is resolved with the whole dialog. So "Why did **he** offer the cop the tickets?" can be read as a question about the wrong person, right after a story about someone else.
- **What someone wants** is not used to find the referent in a question or an answer. If both John and Bill have a bicycle, "he wanted to sell **his** bicycle" and "he wanted to get **his** bicycle" are treated the same: "his" is the most salient of them.
- **Bridging** is not covered: in "John walked into the store. He asked **the owner**", the owner is not related to the store.
- **The answer to "which one?"**: the user can't answer "the green one". They must repeat the command.
- **Nearly equal candidates**: only equally salient candidates are ambiguous. If one is just a little more salient, it is chosen without any sign of doubt.
- **Relative clauses**: in "Is there anything which is bigger than the thing that supports **it**?", "it" is the "anything". It is not found, because an entity counts as mentioned only after its relative clause has been read.
- **Quantifiers**: "every block" can only be the referent of a pronoun within the scope of "every". This is not checked.
- **After the sentence**: when "a block" has been found by executing the sentence, the next sentence can't refer to it by "it".
- **A pronoun before a description**: in "He said that **the farmer** was lost", "he" and "the farmer" are different persons (Chomsky's Principle C). We may resolve them to the same one.
- **Writing descriptions**: "the farmer" is written without checking that the reader will find the right one.
- **Emphasis** is not covered: "John **himself** opened the door". Here the pronoun is not a participant, and not a part of one.
- **Reflexive pronouns and features**: in "Kim saw **herself**" the pronoun remains unresolved if Kim is not known to be female, although Kim is the only candidate.
- **Writing "He saw himself"** is not possible. "He" can't be used, because the entity is also another participant in the clause. The result is "John saw himself".
- **Forward references** are not covered: "When **he** arrived, John was tired".
- **Prepositions of place** are an exception to the clause rule: in "John saw a snake near **him**", "him" can be John.
- **Plurals**, like "they", are not covered.
- **"It"** is only covered when it refers to an entity. It doesn't in "it is raining".
- **Knowledge of the world** is only used if plan analysis has rules for the event. Without rules about hitting and falling, "he" is resolved to John in "John hit Bill. He fell."
- **The number of readings** grows quickly with the number of pronouns and candidates in a sentence.
- **Several answers**: after "What does the box contain? - The blue pyramid and the red pyramid", both are equally salient, and "the pyramid" is ambiguous.

## References

- Ariel, M. (1990). _Accessing Noun-Phrase Antecedents_. Routledge.
- Chomsky, N. (1981). _Lectures on Government and Binding_. Foris. For an introduction, see [chapter 15](https://ling.upenn.edu/~beatrice/syntax-textbook/ch15.html) of Santorini and Kroch, _The syntax of natural language_.
- Grosz, B., Joshi, A. and Weinstein, S. (1995). [Centering: A Framework for Modeling the Local Coherence of Discourse](https://aclanthology.org/J95-2003/). _Computational Linguistics_ 21(2), 203-225.
- Grosz, B. and Sidner, C. (1986). [Attention, Intentions, and the Structure of Discourse](https://aclanthology.org/J86-3001/). _Computational Linguistics_ 12(3), 175-204.
- Heim, I. (1982). _The Semantics of Definite and Indefinite Noun Phrases_. PhD thesis, University of Massachusetts, Amherst.
- Hobbs, J. (1978). Resolving Pronoun References. _Lingua_ 44, 311-338.
- Kamp, H. (1981). A Theory of Truth and Semantic Representation. In: Groenendijk, J., Janssen, T. and Stokhof, M. (eds.), _Formal Methods in the Study of Language_. For an introduction, see [Discourse Representation Theory](https://plato.stanford.edu/entries/discourse-representation-theory/) in the Stanford Encyclopedia of Philosophy.
- Lappin, S. and Leass, H. (1994). [An Algorithm for Pronominal Anaphora Resolution](https://aclanthology.org/J94-4002/). _Computational Linguistics_ 20(4), 535-561.
- Lewis, D. (1979). Scorekeeping in a Language Game. _Journal of Philosophical Logic_ 8, 339-359.
- Merchant, J. (2004). Fragments and ellipsis. _Linguistics and Philosophy_ 27, 661-738.
- Reinhart, T. (1983). Coreference and Bound Anaphora: A Restatement of the Anaphora Questions. _Linguistics and Philosophy_ 6, 47-88.
- Russell, B. (1905). On Denoting. _Mind_ 14, 479-493.
- Vieira, R. and Poesio, M. (2000). [An Empirically Based System for Processing Definite Descriptions](https://aclanthology.org/J00-4003/). _Computational Linguistics_ 26(4), 539-593.
- Wilensky, R. (1978). _Understanding Goal-Based Stories_. PhD thesis, Yale University. Research Report 140.
