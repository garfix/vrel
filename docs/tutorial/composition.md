# Semantic composition

The meaning of a sentence or phrase can be composed of the meaning of its constituent phrases. Known as [Frege's principle](https://en.wikipedia.org/wiki/Principle_of_compositionality), this is the basis of deriving the meaning of a sentence.

Semantic composition as laid out here uses **Entity-Modifier Grammar**, a formalism I developed to make semantic composition easy (easier than [Montague grammar](https://en.wikipedia.org/wiki/Montague_grammar) and [Feature Structure Unification](https://en.wikipedia.org/wiki/Feature_structure)). The technique, and how it compares to other formalisms, is described in [Semantic composition: theory](../techniques/composition.md).

## Semantic attachments

A grammar rule can be extended with a **semantic attachment**, expressed by the "sem" key of a syntactic rule, which expresses the meaning of the phrase covered by the rule. In this library the attachments take the form of lists of atoms. The atom is implemented as a Python tuple.

An atom is a combination of a predicate with some arguments. Examples are `Atom('river', E1)`, `Atom('give', E1, E2, E3)`. The arguments may be variables (as in the example) or values.

For an argument that can be anything, use the anonymous variable `_`. Each `_` is a different variable: `Atom('give', _, E1, _)` tells that someone gives something to `E1`. Import it like the other variables: `from vrel.core.constants import E1, _`.

Most sems are lists of atoms. This allows us to combine sems by simply adding the lists. Sems that don't need to be combinable can just be single atoms, or even simple values.

## Adding semantics to the syntax rule

Here are example rules that demonstrate the typical 2-part structure of a semantic attachment ("sem"):

```python
{
    "syn": "noun(E1) -> 'rivers'",
    "sem": lambda: Atom('river', E1)
},
{
    "syn": "vp(E1) -> verb(E1, E2) np(E2)",
    "sem": lambda verb, np: verb.mod(np)
},
```

Notice that "sem" is formed by a lambda function that returns an atom.

The function `lambda verb, np: ...` is used to import the semantic values of the child nodes. Each child value is appointed a parameter with the same name as the syntactic category it belongs to. In the example above, `verb` is the first consequent of the rule, and `verb` is therefore the name of the first parameter of the function. In the same way, `np` is the second consequent, and therefore the second parameter. Only categories need parameters. Words (like `'river'` or `'two'` have no need for a parameter, as they have no child nodes).

The parameter names are not required to be the same as the syntactic categories, but it is good practice to keep them that way. An exception occurs when the rule has two of the same syntactic categories, as in `term -> term operator term`. In this case append a follow-up number, like `lambda term1, operator, term2`.

The returned value, an atom like `Atom('river', E1)]`, forms the real meaning of the rule. It uses the meanings of its child nodes that were made available through the parameters of the function.

## The composition operations

Calculating the semantics of a phrase is done by three operations: **terminal**, **argument**, **modifier**, **determinater** and **inheritance**.

**terminal** attaches an atom or a literal to a node.

```python
{"syn": "noun(E1) -> 'continents'", "sem": lambda: Atom("continent", E1)},

{"syn": "number(E1) -> 'three'", "sem": lambda: 3},
```

**argument** introduces an atom and uses the semantics of its children as arguments.

```python
{
    # Which countries are bordered by two seas?
    "syn": "s(E1) -> 'which' nbar(E1) 'are' vp(E1) + '?'",
    "sem": lambda nbar, vp: Atom("intent_list", E1, [nbar, vp]),
},
```

Note that the children are always put in a **list** when applied as argument.

Use this operation when one atom **requires** another atom to perform its function, and their order of execution would matter.

**modifier** modifies one child node with another child node. Any amount of modification may be done by a single rule.

```python
{
    "syn": "nbar(E1) -> adjp(E1) nbar(E1)",
    "sem": lambda adjp, nbar: nbar.mod(adjp)
},
{
    "syn": "relative_clause(E1) -> np(E2) preposition(E2, E1) 'which' vp(E2)",
    "sem": lambda np, preposition, vp: vp.mod(np.mod(preposition)),
},
```

If you doubt whether to modify A by B or B by A, use [dependency relations](https://en.wikipedia.org/wiki/Dependency_grammar), and modify the **head** by the **dependent**, but the final choice depends on your application.

The order of the modifiers determines the **scope** of words like "every" and "two": the phrase that is added last has the widest scope. If a rule adds several noun phrases, add the subject last:

```python
{
    # Every parent has two children: they may be different children for each parent
    "syn": "s(E1) -> np(E1) 'has' np(E2)",
    "sem": lambda np1, np2: Atom("have", E1, E2).mod(np2).mod(np1),
},
```

This goes right by itself if the object is added by a rule for `vp`, and the subject by a rule for `s`. See [Scope](../techniques/composition.md#scope).

**determiner** adds a determiner to an atom.

```python
{
    "syn": "np(E1) -> det(E1) nbar(E1)",
    "sem": lambda det, nbar: nbar.with_determiner(det),
},
```

**inheritance** is the simplest operation. The semantics of the parent node are identical to the semantics of its child node.

```python
{"syn": "np(E1) -> nbar(E1)", "sem": lambda nbar: nbar},
```

## Query optimization

The composition phase results in a list of atoms. Executed in this order, a question about a large database may take a long time. The `OptimizerModule` can rewrite the atoms, so that they give the same answer with far fewer queries. It places the atoms with the fewest results first, and isolates the parts of the question that are independent of each other. The technique is described in [Query optimization: theory](../techniques/query-optimization.md).

Add the module to the model:

```python
model = Model([facts, inferences, OptimizerModule()])
```

Make a rule that optimizes the semantics of a sentence. Keep the atoms in this order: `optimize_isolate` needs the result of `optimize_cost_sort`.

```prolog
optimize(SemIn, SemOut) :-
    create_query(SemIn, Q),
    optimize_cost_sort(Q, S),
    optimize_isolate(S, SemOut).
```

Use this rule in the intents that answer a question, before the atoms are executed:

```prolog
intent_list(E1, Sem) :-
    optimize(Sem, SemOpt),
    find_all(E1, SemOpt, Elements),
    out('list', Elements).
```

Don't use it for atoms that change something, like `store`.

### Relation sizes

To place the atoms in the best order, the optimizer needs to know the size of each relation (`relation_size`: the number of facts), and the number of different values of each argument (`argument_size`). An order of magnitude is enough. The constants `SMALL` (10), `MEDIUM` (100), `LARGE` (1000) and `VERY_LARGE` (10000) are in `vrel.core.constants`.

```python
Relation(
    "borders",
    query_function=self.borders,
    relation_size=LARGE,
    parameters=[
        Parameter("country_id1", "area", argument_size=MEDIUM),
        Parameter("country_id2", "area", argument_size=MEDIUM),
    ],
)
```

A relation without a size is placed after the ones that have a size. This is what you want for a relation like `>`, that can only be executed when its arguments are known. An argument without a size has no influence on the order.

The application in `tests/integration/chat80` is a complete example.
