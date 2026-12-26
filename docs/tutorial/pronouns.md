# Pronouns

A pronoun like "he" refers to an entity that was mentioned before. Vrel deals with pronouns in two directions:

- **reading**: finding the entity that a pronoun in the input refers to
- **writing**: deciding if a pronoun can be used for an entity in the output

Both use the same algorithm, because of this rule: _a pronoun can be written only if the reader would resolve it to the intended entity_.

## The algorithm

To find the entity that a pronoun refers to:

1. Take all entities in the dialog that are still **salient**.
2. Remove the **subject** of the clause, if the pronoun is not the subject itself.
3. Remove the entities that don't match the **features** of the pronoun.
4. Choose the entity with the highest saliency. If no entities are left, the pronoun is not resolved.

### Saliency

Saliency is a number that tells how prominent an entity is in the dialog. The dialog context keeps track of it for each entity.

- When an entity is mentioned, its saliency goes up, depending on its syntactic function: subject (`sub`) 3, object (`obj`) 2, indirect object (`iobj`) 1.
- At the start of each new sentence, the saliency of all entities is halved.
- An entity whose saliency is below 0.125 is no longer considered. A subject that is mentioned once can be referred to in the next 4 sentences.

### The subject

In "He asked him where he was", "him" can't be the same person as the subject "He". That would have been "himself". So the subject of the clause is not a candidate for "him".

The clause "where he was" has its own subject, so there "he" can refer to the subject of "asked".

This is about the **syntactic** subject, which is not always the one who performs the action. In "The farmer was asked by him" the subject is the farmer, and "him" can't be the farmer.

### Features

Features are atoms that must be true for the entity. "he" requires that the entity is `male`. The atoms are solved like any other query, so a feature can be stored as a fact, or deduced by a rule:

```prolog
male(`person:John`).
male(E1) :- farmer(E1).
```

All features must match. An entity whose gender is not known does not match "he".

## Example

    John was lost. He pulled over to a farmer standing by the side of the road. He asked him where he was.

In the second sentence John was the subject (saliency 3) and the farmer an object (saliency 2). At the start of the last sentence these are halved, to 1.5 and 1.

| Pronoun | Candidates                           | Result                       |
| ------- | ------------------------------------ | ---------------------------- |
| He      | John (1.5), the farmer (1)           | John, whose saliency is now 3 |
| him     | the farmer (1); John is the subject  | the farmer, now 2            |
| he      | John (3), the farmer (2)             | John                         |

## Reading pronouns

Add the `SameAsModule` and the `PronounModule` to the model.

```python
model = Model([facts, inferences, SameAsModule(), PronounModule()])
```

In the read grammar, add the syntactic functions `sub`, `obj` and `iobj` to the categories that fulfill them:

```python
{
    "syn": "decl(C1) -> sub:np(E1) pred:vp(C1, E1)+'.'",
    "sem": lambda np, vp: Atom("intent_understand", [vp.mod(np)]),
},
```

Sometimes the subject of a clause is not expressed in that clause. In "John asked a farmer to tell him where he was", the farmer is the object of "asked", but also the understood subject of "to tell". On the left-hand side of the rule, place the function before the variable to express this:

```python
{
    "syn": "noun_clause(C1, sub:E1) -> 'to' vp(C1, E1)",
    "sem": lambda vp: vp,
},
```

This makes the farmer the subject within this phrase, so "him" can be John. It does not count as a mention of the farmer. It works the same way in a write grammar.

Give each pronoun a `ref`: a `Reference` with the variable of the pronoun, the variable of the candidate, and the features of the candidate.

```python
{
    "syn": "pronoun(E1) -> 'he'",
    "sem": lambda: Atom("male", E1),
    "ref": Reference(E1, E2, [Atom("male", E2)]),
},
```

Call `resolve_anaphora` in the intent, after the sentence is stored:

```prolog
intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    resolve_anaphora(Reified),
    out('understood').
```

This walks through the parse tree of the sentence, from top to bottom and from left to right. It updates the saliency of the entities, and resolves each pronoun it finds. The result is stored as a `same_as` relation between the pronoun and the entity. From then on, queries treat them as the same entity.

## Writing pronouns

In the write grammar, add the syntactic functions, just like in the read grammar. The generator uses them to keep track of the subject.

```python
{
    "syn": "s() -> sub:desc(E1) 'asked' obj:desc_object(E2)",
    "if": [Atom("last_output", "asked", E1, E2)],
},
```

The function depends on the place in the clause, not on the form of the word. In "This enabled him to ask him", the first "him" is the understood subject (`sub`) of "to ask", even though it is not written as "he".

`check_pronoun` succeeds if the pronoun can be used. Its arguments are the entity, the variable of the candidate, and the features of the candidate.

```python
{
    "syn": "desc(E1) -> 'he'",
    "if": [Atom("check_pronoun", E1, E2, [Atom("male", E2)])],
},
```

Add a rule below it that uses a name or a description, for when the pronoun can't be used.

Writing a sentence does not change the saliency of the entities in it.

## Limitations

- **Ties**: if two candidates have the same saliency, the one that was introduced first is chosen. The pronoun is not treated as ambiguous.
- **Nested clauses**: when reading, the subject of a nested clause remains the current subject after that clause has ended.
- **Reflexive pronouns**, like "himself", are not supported.
- **Forward references**, like "he" in "When he arrived, John was tired", are not supported.
