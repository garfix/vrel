# Semantic composition

> Every small country borders two seas.

A grammar tells which phrases a sentence consists of. This page describes how the same grammar gives the **meaning** of the sentence. Each rule tells how the meaning of a phrase is made from the meanings of its parts. This part of the rule is its **semantic attachment**.

How the phrases are found is described in [Parsing](parsing.md). How to write the attachments in this library is described in the tutorial [Semantic composition](../tutorial/composition.md).

## Rules

1. **Rule by rule**. Each rule of the grammar has one semantic attachment. It uses only the meanings of the direct parts of the phrase.
2. **Shared variables**. The categories of a rule have variables for the entities they are about. The same variable in a rule means the same entity.
3. **Modify by default**. A phrase that adds a condition, modifies the phrase that it belongs to.
4. **Argument if needed**. A phrase is only used as an argument, if the predicate needs the phrase as a whole to do its work.
5. **Quantifiers wait**. A word like "every" stays with its noun, until the meaning of the sentence is complete. Only then its scope is determined.

## The building block

The meaning of a phrase is built from **atoms**. An atom is a predicate with arguments:

    borders(E1, E2)

`E1` and `E2` are variables. They stand for entities: the thing that borders, and the thing that is bordered.

Next to its arguments, an atom can have

- **modifiers**: other atoms, that tell more about the entities
- a **determiner**: a word like "every", "no" or "two", that tells how many of the entities are meant

In the examples these are written behind the atom, between braces and brackets. This is "every small country":

    country(E1) {small(E1)} [every]

## The grammar

This is a grammar for the example. The meaning of each rule is on the right:

| Syntax                             | Meaning                         |
| ---------------------------------- | ------------------------------- |
| `s(E1) -> np(E1) vp(E1)`           | the vp, modified by the np      |
| `vp(E1) -> verb(E1, E2) np(E2)`    | the verb, modified by the np    |
| `np(E1) -> det(E1) nbar(E1)`       | the nbar, with determiner det   |
| `nbar(E1) -> adj(E1) nbar(E1)`     | the nbar, modified by the adj   |
| `nbar(E1) -> noun(E1)`             | the noun                        |
| `verb(E1, E2) -> 'borders'`        | `borders(E1, E2)`               |
| `noun(E1) -> 'country'`            | `country(E1)`                   |
| `noun(E1) -> 'seas'`               | `sea(E1)`                       |
| `adj(E1) -> 'small'`               | `small(E1)`                     |
| `det(E1) -> 'every'`               | `every(E1)`                     |
| `det(E1) -> 'two'`                 | `two(E1)`                       |

### Variables

A category says which entities the phrase is about. A noun phrase is about one entity. The verb "borders" is about two. In a verb phrase only the subject is still open, because the object is inside the phrase:

    vp(E1) -> verb(E1, E2) np(E2)

This rule says: the second entity of the verb is the entity of the noun phrase. That is all that is needed to connect the noun phrase to the right argument of the verb.

The names of the variables have no meaning outside of the rule. `np(E2)` is rewritten by the rule for `np(E1)`. The number of variables does have a meaning: `verb(E1)` is an intransitive verb, and `verb(E1, E2)` is a transitive one.

This simple mechanism covers constructions that look very different:

| Construction   | Example                      | Rule                                                     |
| -------------- | ---------------------------- | -------------------------------------------------------- |
| passive        | is bordered by two seas      | `vp(E1) -> 'is' participle(E2, E1) 'by' np(E2)`          |
| relative clause | a country that borders China | `nbar(E1) -> nbar(E1) 'that' vp(E1)`                    |
| possessive     | Bill's bicycle               | `np(E1) -> np(E2) 's nbar(E1)`                           |
| infinitive     | John wanted to watch the game | `vp(C1, E1) -> verb(C1, E1, C2) 'to' vp(C2, E1)`        |

In the passive, the variables of the verb have changed places. In the last rule, `E1` is used twice: John is the one who wants, and the one who watches. And `C1` and `C2` are **events**: the wanting, and the watching. An event is an entity like any other, so it can have modifiers too, such as the place and the time.

## Composition

The meaning is made in two directions. Entities go down the tree, and meanings go up.

**Down**. The sentence gets an entity `$1`. Each rule passes its entities to its parts. If a rule has a variable that is not on its left-hand side, a new entity is made:

```
s($1)
+- np($1)
|  +- det($1) 'every'
|  +- nbar($1)
|     +- adj($1) 'small'
|     +- nbar($1)
|        +- noun($1) 'country'
+- vp($1)
   +- verb($1, $2) 'borders'
   +- np($2)
      +- det($2) 'two'
      +- nbar($2)
         +- noun($2) 'seas'
```

**Up**. Each word has its meaning, and each phrase combines the meanings of its parts:

| Phrase                | Meaning                                                                       |
| --------------------- | ----------------------------------------------------------------------------- |
| country               | `country($1)`                                                                 |
| small country         | `country($1) {small($1)}`                                                     |
| every small country   | `country($1) {small($1)} [every]`                                             |
| two seas              | `sea($2) [two]`                                                               |
| borders two seas      | `borders($1, $2) {sea($2) [two]}`                                             |
| the whole sentence    | `borders($1, $2) {sea($2) [two], country($1) {small($1)} [every]}`            |

The result is centered around the verb. It still has the structure of the sentence: "small" belongs to the country, and not to the sea.

## The operations

There are only five ways to make a meaning:

| Operation       | Used for                                 | Example                                         |
| --------------- | ---------------------------------------- | ----------------------------------------------- |
| **Terminal**    | words                                    | "country" gives `country(E1)`                   |
| **Inheritance** | a phrase with one part                   | a noun phrase that is just a name               |
| **Modifier**    | adding a condition                       | "small" to "country"                            |
| **Determiner**  | telling how many                         | "every" to "small country"                      |
| **Argument**    | a predicate that works on a whole phrase | "how many countries": `count(E1, [country(E1)])` |

### Modifier or argument?

A modifier is a condition of its own. A small country is a country, and it is small. The order of these conditions doesn't matter, and either of them can be tried first.

Not all phrases are like that. "The largest country" is not a country that is also "largest": it is the largest one _of the countries_. To find it, you need all countries first. So "country" is an argument here:

    largest(E1, [country(E1)])

The same holds for "not", "how many", and an adjective like "former": a former president is not a president. The test is: if the phrase can be true or false of the entity on its own, it is a modifier. If its meaning depends on the other phrase, the other phrase is its argument.

### Head and dependent

"Small country" could also be `small(E1) {country(E1)}`. Which phrase should modify which? The phrase that determines what the whole is about, is the **head**. A small country is a kind of country, and not a kind of small. The other phrase, the **dependent**, modifies the head. So the verb is the head of the sentence, and the noun phrases modify the verb.

## Scope

The meaning of the whole sentence doesn't tell yet how "every" and "two" relate to each other. A **quantifier** has two parts. The **range** is the noun phrase it came with, and the **body** is what is said about it. The **scope** of a quantifier is the part of the meaning that it applies to.

This is determined when the sentence is complete. The structure of the sentence decides: **the phrase that was added last gets the widest scope**. The verb first gets its object, and then the verb phrase gets its subject. So start with the verb, and go through its modifiers in the order in which they were added:

- If the noun phrase has a quantifier, place it around everything that is there already.
- If it doesn't, like "a sea", add its conditions to what is there already. These go before any quantifiers, because a quantifier can only be checked when the entities outside of it are known.

For the example this gives:

    every $1: [country($1), small($1)]
        there are two $2: [sea($2), borders($1, $2)]

For every small country, there are two seas that it borders. They may be different seas for each country. In "Two seas border every country" the seas were added last, and it is the other way around: there are two seas, and these border every country.

The order of the arguments of the verb plays no role. In the passive "Every small country is bordered by two seas", the seas are the first argument: `borders($2, $1)`. But the country is still the subject, and it was added last. So "every" has the widest scope here too.

"Every" needs to know the range and the body separately. For "two" this is not necessary. It just counts the entities that are in both, so these form a single list. It must count _different_ entities: in "Two countries border a sea", a country that borders three seas still counts as one.

"A" is not a quantifier here, but its place matters just as much. Compare

| Sentence                     | Meaning                                                       | The same one?                   |
| ---------------------------- | ------------------------------------------------------------- | ------------------------------- |
| Every country borders a sea. | `every $1: [country($1)] [borders($1, $2), sea($2)]`          | each country may have its own sea |
| A country borders every sea. | `country($1), every $2: [sea($2)] [borders($1, $2)]`          | it is one country for all seas  |

If there are no quantifiers at all, the meaning is just a list of conditions. "Which small countries border a sea?" becomes

    country($1), small($1), borders($1, $2), sea($2)

Such a list is easy to work with. A question can be [optimized](query-optimization.md) by changing the order. If the sentence is a statement, the conditions are the facts to store.

## Rules for constructions

The rules above are general. But a phrase of several words can also have a meaning of its own, that doesn't follow from the parts. This needs no special treatment. The attachment belongs to the rule, and the rule may contain any number of words:

    noun(E1) -> 'liquor' 'store'                            liquor_store(E1)
    s(E1) -> 'what' nbar(E1) 'are' 'there' '?'              list E1, with argument nbar

The first one is an **idiom**. The second one is a **construction**: the words "what ... are there" together tell that this is a question that asks for a list. No single word means that.

So there is a choice between a few general rules, and many specific ones. General rules cover more sentences. Specific rules are easier to write, and give fewer unwanted analyses. A good compromise is to use specific rules for the sentence as a whole, and general ones for the phrases inside.

## Limitations

- **One scope**. The scope only depends on the structure of the sentence, and the other readings are not found. "Every country borders two seas" could also be about the same two seas for all countries. And in "A representative of every company came", people think of a different representative for each company, although "every company" is inside the other phrase.
- **Quantifiers without a body**. A quantifier is only used if its noun phrase modifies another phrase. In "Is there no ocean?" the noun phrase stands on its own, and "no" is ignored. So the answer is "yes" if there is an ocean.
- **Quantifiers in commands**. "Two" checks if there are two, as in a question. It doesn't choose two entities to act upon, as is needed for "Pick up two blocks".
- **"Every" without any**. "Every country that borders no sea is small" fails if there are no such countries. In logic it is true then. To people it just sounds odd.
- **One entity per variable**. In "John and Bill like Mary", the verb has one subject, but it must be used for two people. The operations can't make two copies of the verb phrase.
- **No features**. A category only has entities, and no properties like singular or past. So "every countries" is accepted, unless singular and plural get their own categories.
- **Distant parts**. In "What are the countries from which a river flows into the Black Sea?", the country is far away from "flows". Its variable must be passed along by all rules in between, and these need an extra variable for it.
- **No check**. An attachment can be any piece of code. Nothing prevents it from looking inside the meaning of a part, or from leaving it out.

## Relation to the literature

### The principle

That the meaning of a phrase depends on the meanings of its parts, and how these are combined, is the **principle of compositionality**. It is usually attributed to Frege. Montague (1973) showed that it can be worked out precisely for a part of English. He gives each rule of the syntax a rule that translates it to logic. Bach (1976) called this the **rule-to-rule hypothesis**.

Knuth (1968) had the same idea for programming languages. In his **attribute grammar** each rule has functions that calculate the properties of a phrase. He distinguishes _inherited_ attributes, that go down the tree, and _synthesized_ attributes, that go up. In these terms, the variables on this page are inherited, and the meaning is synthesized.

The name **semantic attachment** is used by Jurafsky and Martin (2009). They mention that an attachment could be any piece of program code, but prefer a more principled way: such code gives little guidance to the writer of the grammar, and can produce things that have no meaning in logic. This library does allow any code. The five operations are meant to give the guidance, but the library doesn't enforce them.

Not everyone paired the rules. In LUNAR, Woods (1977) kept the semantic rules separate, and let them look as deep into the parse tree as needed. He found the pairing "clean and straightforward", but less convenient for natural language, because its structure differs more from the logic.

### The same sentence in other formalisms

All of these combine "every country" with "borders China". They differ in how the subject gets into the verb phrase:

| Formalism                                     | How "every country" and "borders China" are combined                                                          |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Montague grammar                              | The noun phrase is a function that is applied to the verb phrase                                              |
| Definite clause grammar                       | The meaning of the noun phrase has a gap for the verb phrase, that is filled by unification                    |
| Unification-based interpretation (Moore)      | The verb phrase has a feature for its subject, that is unified with the noun phrase. For quantifiers, functions are used |
| Schubert and Pelletier                        | The noun phrase becomes an argument of the verb phrase, and its quantifier is given a scope later              |
| Minimal Recursion Semantics                   | The lists of predications are joined, and their variables are equated. Constraints limit the scope             |
| This page                                     | The noun phrase modifies the verb phrase, and shares its variable. The quantifier is given a scope later       |

**Montague grammar**. All meanings are functions, written in the **lambda calculus**, and phrases are combined by applying one to the other. "Every country" is a function that takes a property, and tells if all countries have it:

    every country     λP. for all x: if country(x) then P(x)
    borders China     λy. borders(y, china)

This is precise and very general. "John and Bill like Mary" is no problem, for example, because a function can be used twice. The price is that all noun phrases must have this form, even a simple name, and that a verb must be written as a function that expects such functions. Here a noun phrase is just a condition on an entity, and a variable takes over the work of the function. Moore (1989) shows why this is possible: most functions are only there to give a variable a value, and unification can do that directly.

Heim and Kratzer (1998), a standard textbook in this tradition, also have a second operation next to function application. Their **predicate modification** combines "city" and "in Texas" to: it is a city, and it is in Texas. It resembles the modifier on this page. The difference is in what is normal. For them it is an addition, and they discuss if it is really needed. Here it is the default, and the argument is the exception.

**Definite clause grammar**. Of all formalisms this one is the closest to ours. Pereira and Warren (1980) also give the categories variables for the entities. Their rule for a sentence is

    sentence(P) --> noun_phrase(X, P1, P), verb_phrase(X, P1).

`X` is our `E1`. But the meanings `P1` and `P` are arguments of the category as well. The noun phrase determines the meaning `P` of the sentence, and it has a gap for the meaning `P1` of the verb phrase. This takes care of the scope at once, but it also means that the scope is fixed by the grammar. By separating entities and meaning, our categories only have variables for entities, and the attachment only handles meanings.

**Quantifiers that wait**. Schubert and Pelletier (1982) also have pairs of simple rules, and leave the quantifier with its noun. Its scope is determined after parsing. This way an ambiguous scope doesn't need extra rules in the grammar. Hobbs and Shieber (1987) call such a noun phrase in the place of an argument a **complex term**, and give an algorithm that finds all possible scopes. Our modifier with a determiner is similar. But we only produce a single scope.

**Minimal Recursion Semantics**. Copestake et al. (2005) represent the meaning as a flat list of _elementary predications_, that are like our atoms. They have two ways to combine phrases, and these are the same two as ours. **Intersective** combination joins the lists: "white cat" is `white(x), cat(x)`. **Scopal** combination makes one an argument of the other, for a word like "probably". This representation is used in very large grammars, so it is a good sign that the two operations return there.

In an earlier article, Copestake et al. (2001) describe the composition as an algebra. Each phrase has a _hook_, the entity it is about, and _holes_, the entities it still needs. A rule fills the hole of one phrase with the hook of another by equating the variables. In our rule `vp(E1) -> verb(E1, E2) np(E2)`, `E2` is the hook of the noun phrase, and one of the holes of the verb. The differences are that our holes have no names, but only a position, and that we keep the structure of the sentence, and make the list only at the end. For the scope, they leave open what isn't known, and describe all possible readings in one structure.

### The same grammar in other notations

To compare how the rules look, this is a grammar for a single sentence, written in each of the formalisms:

> Every small country borders a sea.

The notations are taken from the sources, and adapted to this sentence. For the first three, the meaning of the whole sentence follows from the rules alone. For the last three, the scope is determined afterwards.

**Lambda calculus**, in the notation of Jurafsky and Martin:

    S -> NP VP              NP(VP)
    VP -> Verb NP           Verb(NP)
    NP -> Det Nominal       Det(Nominal)
    Nominal -> Adj Nominal  Adj(Nominal)
    Nominal -> Noun         Noun
    Det -> every            λP.λQ.∀x (P(x) ⇒ Q(x))
    Det -> a                λP.λQ.∃x (P(x) ∧ Q(x))
    Adj -> small            λP.λx.(small(x) ∧ P(x))
    Noun -> country         λx.country(x)
    Noun -> sea             λx.sea(x)
    Verb -> borders         λW.λz.W(λx.borders(z, x))

    ∀x (small(x) ∧ country(x) ⇒ ∃y (sea(y) ∧ borders(x, y)))

**Definite clause grammar**, after Pereira and Warren. This is a program that can be executed by Prolog:

    sentence(P) --> noun_phrase(X, P1, P), verb_phrase(X, P1).
    verb_phrase(X, P) --> verb(X, Y, P1), noun_phrase(Y, P1, P).
    noun_phrase(X, P1, P) --> determiner(X, P2, P1, P), nbar(X, P2).
    nbar(X, P1 & P2) --> adjective(X, P1), nbar(X, P2).
    nbar(X, P) --> noun(X, P).
    determiner(X, P1, P2, all(X):(P1 => P2)) --> [every].
    determiner(X, P1, P2, exists(X):(P1 & P2)) --> [a].
    adjective(X, small(X)) --> [small].
    noun(X, country(X)) --> [country].
    noun(X, sea(X)) --> [sea].
    verb(X, Y, borders(X, Y)) --> [borders].

    all(X):(small(X) & country(X) => exists(Y):(sea(Y) & borders(X, Y)))

**Unification-based interpretation**, after Moore. These are only the semantic rules. Each has the name of a syntactic rule, that is written separately. The first pair of a rule is the phrase, the others are its parts. A pair has a meaning and a category with features. `X\P` is a function, like `λX.P`:

    sem(s_np_vp,       [(Np, s:[]),
                        (Np, np:[bodypred=X\Vp]),
                        (Vp, vp:[subjval=X])]).
    sem(vp_v_np,       [(Np, vp:[subjval=X]),
                        (V, v:[subjval=X, objval=Y]),
                        (Np, np:[bodypred=Y\V])]).
    sem(np_det_nbar,   [(Det, np:[bodypred=X\B]),
                        (Det, det:[var=X, range=N, body=B]),
                        (N, nbar:[argval=X])]).
    sem(nbar_adj_nbar, [(and(A, N), nbar:[argval=X]),
                        (A, adj:[argval=X]),
                        (N, nbar:[argval=X])]).

    every      (every(X, R, B), det:[var=X, range=R, body=B])
    a          (some(X, R, B), det:[var=X, range=R, body=B])
    small      (small(X), adj:[argval=X])
    country    (country(X), nbar:[argval=X])
    sea        (sea(X), nbar:[argval=X])
    borders    (borders(X, Y), v:[subjval=X, objval=Y])

    every(X, and(small(X), country(X)), some(Y, sea(Y), borders(X, Y)))

**Schubert and Pelletier**. A rule has a syntactic and a semantic part. `NP'` is the meaning of the noun phrase. Square brackets have the subject first, round brackets the predicate, and angle brackets are for a quantifier that has no scope yet. The words are just listed by category:

    <[(S) (NP) (VP)],   [NP' VP']>
    <[(VP) (V) (NP)],   (V' NP')>
    <[(NP) (Q) (AN)],   <Q' AN'>>
    <[(AN) (ADJP) (N)], (ADJP' N')>
    <[(AN) (N)],        N'>

    Q = {every, a},  ADJP = {small},  N = {country, sea},  V = {borders}

    [<every (small country)> borders <a sea>]

**Minimal Recursion Semantics**, in the algebra of Copestake et al. (2001). The structure is in the words. A phrase has a hook, holes, predications, and conditions on the scope (holes that are empty are left out). A rule only tells which hole is filled:

    S -> NP VP              fill subj of VP with NP
    VP -> V NP              fill comp of V with NP
    NP -> Det N             fill spec of Det with N
    N -> Adj N              fill mod of Adj with N

    every      [h1, x] {[h2, x] spec}              [h3: every(x, h4, h5)]    [h4 =q h2]
    a          [h1, x] {[h2, x] spec}              [h3: a(x, h4, h5)]        [h4 =q h2]
    small      [h1, x] {[h1, x] mod}               [h1: small(x)]
    country    [h1, x] {}                          [h1: country(x)]
    sea        [h1, x] {}                          [h1: sea(x)]
    borders    [h1, e] {[h2, x] subj, [h3, y] comp}  [h1: borders(e, x, y)]

    h1: every(x, h2, h3), h4: small(x), h4: country(x), h5: borders(e, x, y),
    h6: a(y, h7, h8), h9: sea(y),   h2 =q h4, h7 =q h9

**This page**:

    s(E1) -> np(E1) vp(E1)          vp, modified by np
    vp(E1) -> verb(E1, E2) np(E2)   verb, modified by np
    np(E1) -> det(E1) nbar(E1)      nbar, with determiner det
    nbar(E1) -> adj(E1) nbar(E1)    nbar, modified by adj
    nbar(E1) -> noun(E1)            noun
    det(E1) -> 'every'              every(E1)
    det(E1) -> 'a'                  -
    adj(E1) -> 'small'              small(E1)
    noun(E1) -> 'country'           country(E1)
    noun(E1) -> 'sea'               sea(E1)
    verb(E1, E2) -> 'borders'       borders(E1, E2)

    borders($1, $2) {sea($2), country($1) {small($1)} [every]}

The word "a" has no meaning of its own here. In this library, a rule is written like this:

```python
{"syn": "vp(E1) -> verb(E1, E2) np(E2)", "sem": lambda verb, np: verb.mod(np)},
```

#### An extra construction

> Every small country is bordered by a sea.

This is what must be added for the passive, in the three notations where the syntax and the meaning are written together:

| Notation                | Rules                                                                                                     |
| ----------------------- | --------------------------------------------------------------------------------------------------------- |
| Lambda calculus         | `VP -> is Participle by NP` with `Participle(NP)`<br>`Participle -> bordered` with `λW.λz.W(λx.borders(x, z))` |
| Definite clause grammar | `verb_phrase(X, P) --> [is], participle(Y, X, P1), [by], noun_phrase(Y, P1, P).`<br>`participle(X, Y, borders(X, Y)) --> [bordered].` |
| This page               | `vp(E1) -> 'is' participle(E2, E1) 'by' np(E2)` with "participle, modified by np"<br>`participle(E1, E2) -> 'bordered'` with `borders(E1, E2)` |

Schubert and Pelletier follow Gazdar in using a **metarule**: a rule that makes a passive rule from each active one. So they don't need to write any new rule for a verb.

#### What to compare

The length of the rules isn't all that counts. These are the places where the work is done:

| Formalism               | The rules for phrases           | The word "every"                         | The verb "borders"                        | Scope                              |
| ----------------------- | ------------------------------- | ---------------------------------------- | ----------------------------------------- | ---------------------------------- |
| Lambda calculus         | apply one part to the other     | a function of two properties             | a function of a noun phrase and an entity | by the rules, one reading          |
| Definite clause grammar | pass entities and meanings      | a formula with two gaps                  | a relation between two entities           | by the rules, one reading          |
| Moore                   | unify features                  | a formula with two gaps                  | a relation, with a feature for each entity | by the rules, one reading         |
| Schubert and Pelletier  | apply one part to the other     | a word                                   | a word                                    | afterwards, several readings       |
| Minimal Recursion Semantics | name the hole to fill       | a predication with a condition on the scope | a predication, with a hole for each entity | left open, several readings     |
| This page               | modify one part by the other    | a word with an entity                    | a relation between two entities           | afterwards, one reading            |

### Questions, statements and commands

The example is a statement. The rules for noun phrases and verb phrases can be used for a question or a command as well. This is a command:

> Pick up every block.

It has no subject, but it is clear who must do it: "you". And the meaning must tell that it is a command. This takes a separate rule for the sentence:

| Formalism                   | A command                                                                                                        |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Lambda calculus             | `S -> VP` with `IMP(VP(DummyYou))`. There are also operators for statements and for two kinds of questions (Jurafsky and Martin) |
| Definite clause grammar     | `sentence(command(P)) --> verb_phrase(you, P).` This rule is ours, it is not in the article                      |
| Minimal Recursion Semantics | The event of the verb has a property that says it is a command, and the subject is an invisible pronoun ([English Resource Grammar](https://delph-in.github.io/docs/erg/ErgSemantics_Imperatives/)) |
| Moore; Schubert and Pelletier | Not treated in the articles                                                                                    |
| This page                   | An **intent**: `s() -> vp(C1, E1)` with an atom like `intent_command([vp])`                                      |

An intent is an atom that has the meaning of the sentence as its argument. Its predicate says what must be done with this meaning: find the entities, tell if it is true, store it, or carry it out. The operators of Jurafsky and Martin have the same place in the meaning. The difference is that an intent is executed, like any other atom: the application defines it with a rule.

Montague (1973) only treats statements, and remarks in a footnote that conditions for truth are not appropriate for the other kinds: a command needs conditions for being _fulfilled_, and a question needs a description of a correct answer.

The kind of sentence also matters for the quantifiers. For the question "Do you hold two blocks?" they must be counted. For "Pick up two blocks" they must be _chosen_, and then picked up one by one. LUNAR (Woods, 1977) has quantifiers for commands. "Print out five samples that contain silicon" repeats the command for five samples, and each command tells if it succeeded, because there may not be five.

### Scope

People often prefer the order of the words. LUNAR used that order, unless there was a reason not to. Chat-80 (Warren and Pereira, 1982) has rules that tell which determiners usually "govern" others. "Each", for example, takes a wide scope, wherever it is in the sentence. The order of the words only decides if these rules don't.

We use the structure instead. In a simple sentence the result is the same, because the subject comes first, and is also the highest noun phrase in the tree. That the scope follows from the place in the tree is an old idea in linguistics too. In the theory of Reinhart (1976), it depends on which phrase is higher in the structure of the sentence as it is spoken. É. Kiss and Pafel (2017) mention two problems of this theory: it can't explain why a sentence with a quantified subject and object can have two readings, and it gives the wrong one for "Many children in every city are waiting for Santa Claus". These are the same limitations as ours.

The choice depends on more than form. "Every restaurant has a menu" can mean that they share a single menu, but nobody will think so. Jurafsky and Martin call this choice "a largely unsolved problem".

### Events

The idea that a verb has an extra argument for the event is from Davidson (1967). In "Jones buttered the toast in the bathroom with a knife at midnight", all of these phrases tell something about the same event. So they can be separate conditions, and any of them can be left out. This is why events fit well with modifiers. Davidson left out "slowly": a crossing of the Channel may be slow, although the same swim was fast. An application that treats such an adverb as a modifier of the event, ignores this problem.

### Specific rules

Grammars with categories for a limited subject are called **semantic grammars** (Brown and Burton, 1975). Jurafsky and Martin note that most systems for a limited domain use some form of it. Our rules for whole sentences are like that. And in **construction grammar** (Fillmore et al., 1988) idioms are not exceptions, but are at the center of the theory.

### Modifier Structure Grammar

Of the formalisms on this page, **Modifier Structure Grammar** (Dahl and McCord, 1983) is the closest to this one. Its categories have variables for entities too, and the parts of a phrase are its modifiers:

    sent --> nounph(X), verbph(X).
    verbph(X) --> verb(X,Y), nounph(Y).
    noun(X): g-Pred --> [N], {n(N,X,Pred)}.

Most rules for phrases have no semantics. Each part modifies the phrase above it, and an _operator_ of the word tells how: `g` adds a condition, and other operators fill in a quantifier. In our grammar the words are plain atoms, and the rule tells what modifies what.

Scope is determined afterwards in both. They use the order of the words, but "every" goes before "a". So in "A country borders every sea" there may be a different country for each sea. Here it is one country for all seas.

Their main goal was to handle "and". The parser does this for all categories at once, and the meaning of the rest of the sentence is copied if needed. Our operations can't do this (see [Limitations](#limitations)).

### What is our own

None of the parts of this technique is new. The combination is what makes it simple: variables for entities on the categories, as in definite clause grammar, a separate attachment that builds the meaning, as in the rule-to-rule approach, and a noun phrase that _modifies_ the verb, related to modifier structure grammar. This library calls it **Entity-Modifier Grammar**, after its two main ideas: categories have variables for entities, and a phrase modifies the phrase that it belongs to.

It gives up precision for this simplicity. Montague's rules have a mathematical interpretation, so that it can be proven what follows from a sentence. Here the meaning of the atoms is what the application does with them.

## References

- Bach, E. (1976). An extension of classical transformational grammar. Mimeo, University of Massachusetts, Amherst.
- Brown, J. S. and Burton, R. R. (1975). Multiple representations of knowledge for tutorial reasoning. In _Representation and Understanding_. Academic Press.
- Copestake, A., Flickinger, D., Pollard, C. and Sag, I. A. (2005). [Minimal Recursion Semantics: An Introduction](https://www.cl.cam.ac.uk/~aac10/papers/mrs.pdf). _Research on Language and Computation_ 3, 281-332.
- Copestake, A., Lascarides, A. and Flickinger, D. (2001). [An Algebra for Semantic Construction in Constraint-based Grammars](https://aclanthology.org/P01-1019/). _Proceedings of the 39th Annual Meeting of the ACL_, 140-147.
- Dahl, V. and McCord, M. C. (1983). [Treating Coordination in Logic Grammars](https://aclanthology.org/J83-2002/). _American Journal of Computational Linguistics_ 9(2), 69-91.
- Davidson, D. (1967). The Logical Form of Action Sentences. In _The Logic of Decision and Action_. University of Pittsburgh Press.
- É. Kiss, K. and Pafel, J. (2017). [Quantifier Scope Ambiguities](https://www.ling.uni-stuttgart.de/institut/ilg/team/Dateien/KissPafel-2017-Quantifier-scope-ambiguities.pdf). In _The Wiley Blackwell Companion to Syntax_, 2nd edition.
- Fillmore, C. J., Kay, P. and O'Connor, M. C. (1988). Regularity and idiomaticity in grammatical constructions: The case of _let alone_. _Language_ 64(3), 501-538.
- Heim, I. and Kratzer, A. (1998). _Semantics in Generative Grammar_. Blackwell.
- Hobbs, J. R. and Shieber, S. M. (1987). [An Algorithm for Generating Quantifier Scopings](https://aclanthology.org/J87-1005/). _Computational Linguistics_ 13(1-2), 47-63.
- Jurafsky, D. and Martin, J. H. (2009). _Speech and Language Processing_, 2nd edition. Chapter 18: Computational Semantics. Prentice Hall.
- Knuth, D. E. (1968). [Semantics of Context-Free Languages](https://doi.org/10.1007/BF01692511). _Mathematical Systems Theory_ 2(2), 127-145.
- Montague, R. (1973). The Proper Treatment of Quantification in Ordinary English. In _Approaches to Natural Language_. Reidel.
- Moore, R. C. (1989). [Unification-Based Semantic Interpretation](https://aclanthology.org/P89-1005/). _Proceedings of the 27th Annual Meeting of the ACL_, 33-41.
- Pereira, F. C. N. and Warren, D. H. D. (1980). Definite Clause Grammars for Language Analysis. _Artificial Intelligence_ 13, 231-278.
- Reinhart, T. (1976). _The syntactic domain of anaphora_. PhD thesis, MIT.
- Schubert, L. K. and Pelletier, F. J. (1982). [From English to Logic: Context-Free Computation of "Conventional" Logical Translation](https://www.cs.rochester.edu/~schubert/papers/from-english-to-logic82.pdf). _American Journal of Computational Linguistics_ 8(1), 26-44.
- Warren, D. H. D. and Pereira, F. C. N. (1982). [An Efficient Easily Adaptable System for Interpreting Natural Language Queries](https://aclanthology.org/J82-3002/). _American Journal of Computational Linguistics_ 8(3-4), 110-122.
- Woods, W. A. (1977). Semantics and Quantification in Natural Language Question Answering. _Advances in Computers_ 17, 1-87.
