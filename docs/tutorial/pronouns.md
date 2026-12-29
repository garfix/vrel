# Pronouns and definite descriptions

This page shows how to let an application read and write pronouns, and read definite descriptions like "the farmer". The technique behind it is described in [Pronouns and definite descriptions: theory](../techniques/pronouns.md).

## Reading pronouns

Add the `SameAsModule` and the `PronounModule` to the model.

```python
model = Model([facts, inferences, SameAsModule(), PronounModule()])
```

In the read grammar, add the syntactic functions `sub`, `obj`, `iobj` and `obl` to the categories that fulfill them:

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

Give each pronoun a `ref`: a `Reference` with the variable of the pronoun. The `sem` of the rule describes the referent: "he" refers to an entity that is known to be male.

```python
{
    "syn": "pronoun(E1) -> 'he'",
    "sem": lambda: Atom("male", E1),
    "ref": Reference(E1, pronoun=True),
},
```

For a reflexive pronoun, add `reflexive=True`. It then refers to another participant in the same clause:

```python
{
    "syn": "pronoun(E1) -> 'himself'",
    "sem": lambda: Atom("male", E1),
    "ref": Reference(E1, pronoun=True, reflexive=True),
},
```

A definite description has a `ref` as well, without `pronoun=True`. Its referent need not have been mentioned:

```python
{
    "syn": "np(E1) -> 'the' nbar(E1)",
    "sem": lambda nbar: nbar,
    "ref": Reference(E1),
},
```

The `sem` of this rule is used to search for the referent, so it must contain the complete description. Attach modifiers to the `nbar`, not to the `np`. This way "in the box" is a part of "the block in the box":

```python
{"syn": "nbar(E1) -> nbar(E1) pp(E1)", "sem": lambda nbar, pp: nbar.mod(pp)},
```

The predicates in the description must be relations in the model.

The same goes for a possessive pronoun. The `sem` must contain the relation between the owner and the thing, here `of`. If only Bill is known to have a bicycle, "his bicycle" will be Bill's, even if John is more salient:

```python
{
    "syn": "np(E1) -> possessive_pronoun(E2) nbar(E1)",
    "sem": lambda pronoun, nbar: nbar.mod(Atom("of", E1, E2)).mod(pronoun),
    "ref": Reference(E1),
},
```

A command has an understood subject, "you". Give it one, so that it is a clause of its own. Without it, "it" can't be the block in "grasp a block and put it into the box":

```python
{"syn": "command(sub:E1) -> 'grasp' obj:np(E2)", "sem": lambda np: Atom("grasp", E1, E2).mod(np)},
```

### Questions and commands

Call `resolve_anaphora` in the intent, and use its result. The variables of the pronouns and descriptions have been replaced by their referents:

```prolog
intent_explanation(Question) :-
    resolve_anaphora(Question, Resolved, Unresolved),
    explain(Resolved, Explanation),
    out('explanation', Explanation).
```

The referent is either a known entity, or a variable of another phrase in the same sentence.

Only the variables _inside_ the first argument are replaced. If an intent also has a separate argument, like `E1` in `intent_list(E1, Sem)`, and `E1` belongs to a reference, then `E1` no longer occurs in `Resolved`.

### Unresolved references

The third argument, `Unresolved`, lists the references that have no candidates, or several that are equally salient. An application may ignore it. But a command with an unresolved "it" applies to _anything_, so it's better to check:

```prolog
intent_command(Sem) :-
    resolve_anaphora(Sem, Resolved, Unresolved),
    (
        not_empty(Unresolved),
        out('unresolved', Unresolved)
    ;
        create_query(Resolved, Query),
        exec(Query),
        out('done')
    ).
```

Each element is an atom `unresolved(Phrase, Candidates)`. The phrase is a text, like "the pyramid". The write grammar takes the first one, and chooses a response:

```python
{
    "syn": "s() -> 'I don\\'t understand which one you mean'",
    "if": """
        last_output('unresolved', Unresolved),
        Unresolved = unresolved(Phrase, Candidates),
        not_empty(Candidates)
    """,
},
{
    "syn": "s() -> 'I don\\'t know what you mean by' format(Phrase)",
    "if": """
        last_output('unresolved', Unresolved),
        Unresolved = unresolved(Phrase, Candidates)
    """,
    "format": lambda phrase: f'"{phrase}"',
},
```

### Stories

If you don't use [plan analysis](plan-analysis.md), call `resolve_anaphora` after the sentence is stored:

```prolog
intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    resolve_anaphora(Reified, Resolved, Unresolved),
    out('understood').
```

The entities in the reified sentence have ids already, so `Resolved` is the same as `Reified` here. The references are stored as `same_as` relations.

With plan analysis, call `find_readings` instead. It returns all [readings](../techniques/pronouns.md#readings) of the sentence, and stores nothing. `analyze_plans` chooses one of them:

```prolog
intent_understand(Story) :-
    reify(Story, Reified),
    create_records(Reified, Records),
    store(Records),
    find_readings(Story, Readings),
    analyze_plans(Readings, Identities),
    store(Identities),
    out('understood').
```

Note that `find_readings` takes `Story`, not `Reified`. Each reading is an atom `reading(Atoms, Identities)`. The atoms are the reified sentence, in which the references have been replaced by their referents. The identities are the `same_as` atoms that belong to it. Don't forget to store them.

### How it works

`resolve_anaphora` walks through the parse tree of the sentence, from top to bottom and from left to right. It adds the mentions of the entities, and resolves each pronoun and definite description it finds. If two entities are equally salient, the phrase is not resolved. The result is stored as a `same_as` relation between the phrase and the entity. From then on, queries treat them as the same entity.

## Writing pronouns

In the write grammar, add the syntactic functions, just like in the read grammar. The generator uses them to find the participants of the clause.

```python
{
    "syn": "s() -> sub:desc(E1) 'asked' obj:desc_object(E2)",
    "if": "last_output('asked', E1, E2)",
},
```

A rule with a subject starts a new clause. So a rule can have only one subject. Give a nested clause its own rule:

```python
{"syn": "goal(E1) -> sub:desc(E1) 'wanted' 'to' 'know' 'where' was(E1)"},
{"syn": "was(E1) -> sub:desc(E1) 'was'"},
```

This holds for the read grammar as well.

`check_pronoun` succeeds if the pronoun can be used. Its arguments are the entity, the variable of the candidate, and the features of the candidate.

```python
{
    "syn": "desc(E1) -> 'he'",
    "if": "check_pronoun(E1, E2, male(E2))",
},
```

The first argument is the entity that you want to write about. The variable stands for the entity that the reader looks for: each candidate is tried in its place. The features are what the pronoun tells the reader about it.

"His bicycle" tells the reader more than "his": this is someone who owns a bicycle. So pass the noun to the rule for the pronoun, and add it to the features:

```python
{
    "syn": "possession(E1) -> possessor(E2, Noun) literal(Noun)",
    "if": "of(E1, E2), resolve_noun(E1, Noun)",
},
{
    "syn": "possessor(E1, Noun) -> 'his'",
    "if": "check_pronoun(E1, E2, (male(E2), owns(E2, Noun)))",
},
{
    "syn": "possessor(E1, Noun) -> literal(Name)+'\\'s'",
    "if": "resolve_name(E1, Name)",
},
```

The first rule finds the actual owner. `owns` is tried on all candidates: if another, more salient person owns a bicycle as well, "his" can't be used, and the name is written.

`resolve_noun` and `owns` are rules of the application. Each noun needs its own `resolve_noun`; the grammar remains the same:

```prolog
resolve_noun(E1, 'bicycle') :- bicycle(E1).

owns(E1, Noun) :- of(E2, E1), resolve_noun(E2, Noun).
```

`check_reflexive_pronoun` does the same for reflexive pronouns. Use it only for phrases that can't be the subject:

```python
{
    "syn": "desc_object(E1) -> 'himself'",
    "if": "check_reflexive_pronoun(E1, E2, male(E2))",
},
```

Add a rule below it that uses a name or a description, for when the pronoun can't be used.

A written sentence is taken to be the answer to a question. So only the entities in the question and the answer compete for the pronoun, not those in the story before it. An entity that is only mentioned in the story, never gets a pronoun in the answer. See [Answers](../techniques/pronouns.md#answers).

The mentions in a written sentence count just like those of the user. After the answer "Yes, John", the user can ask "Did he leave?". This only works if the phrase has a syntactic function. In a short answer, use the function that it has in the full sentence:

```python
{
    # John [left]
    "syn": "s() -> 'Yes,' sub:desc(E1)",
    "if": "last_output('yes', E1)",
},
```

A sentence without mentions, like "OK", has no effect on the saliency of the entities.
