# Parsing

This page shows how to create a parser, and how to write the syntax of a read grammar. The technique behind it is described in [Parsing: theory](../techniques/parsing.md). See [Simple grammar](simple-grammar.md) for an overview of the notation.

## Create a parser

A parser turns a sentence into one or more parse trees, with the rules of a grammar. Consider this simple grammar. The semantics of the rules (`sem`) is left out here; it is described in [Composition](composition.md).

```python
grammar = [
    { "syn": "s(V) -> np(E1) vp(V, E1)" },
    { "syn": "vp(V, E1) -> verb(V) np(E1)" },
    { "syn": "np(E1) -> noun(E1)" },
    { "syn": "noun(E1) -> proper_noun(E1)" },
    { "syn": "proper_noun(E1) -> 'john'" },
    { "syn": "proper_noun(E1) -> 'mary'" },
    { "syn": "verb(V) -> 'loves'" },
]

parser = BasicParser()
parser.add_grammar_rules(grammar)
```

The variables `E1` and `V` that you see after each category within brackets, help to integrate the semantics of child nodes with their parent. You will see how they are important when we get to semantics. Use `_` for a variable that plays no role in the rule, as in `s(_) -> np(E1) vp(E1)`.

This is the parse tree of "John loves Mary":

```
s
+- np
|  +- noun
|     +- proper_noun
|        +- john 'John'
+- vp
   +- verb
   |  +- loves 'loves'
   +- np
      +- noun
         +- proper_noun
            +- mary 'Mary'
```

All sequences of spaces, tabs and newlines in the input are replaced by a single space.

## Character strings and regular expressions

A character string like `'mary'` matches exactly this text. The case of the input is ignored.

In stead of character strings, you can also use a regular expression like `/\w+/` or `/\d+/`. Use it for names and other words that can't be listed in full in the grammar.

```python
{
    "syn": "proper_noun(E1) -> /\\w+/",
}
```

A regular expression matches any word, also the ones that have a rule of their own. The parser only keeps the trees with [the least number of regular expressions](../techniques/parsing.md#known-words-first).

## Delimiters

The default delimiter between two phrases or words is the space (" "). However, when no space is expected, use the `+` delimiter to glue them together:

```python
{
    "syn": "s(E1) -> 'does' np(E1) vp_nosub_obj(E1)+'?'",
}
```

If a space is optional but not required, use the tilde delimiter: `~`:

```python
{
    "syn": "s(E1) -> 'does' np(E1) vp(E1)~'?'",
}
```

This says: the sentence ends with a question mark, possibly preceded by space.

## Optional words

A word can be made optional by adding a "?" after it.

```python
{
    "syn": "s(E1) -> np(E1) 'is' 'a'? 'part' 'of' np(E2)",
}
```

This will match both "is a part of" and "is part of".

## Morphological analysis

The `+` delimiter is essential in analyzing the parts of a word. The following rules ignore the plural suffix "s". The first rule is the common rule. The second one is for words that end with "ies": cities -> city.

```python
{
    "syn": "noun(E1) -> noun(E1)+'s'",
    "sem": lambda noun: noun
},
{
    "syn": "noun(E1) -> /\\w+/+'ies'",
    "sem": lambda token: Atom(token+'y', E1)
}
```

## Multiple sentences

The category `s` is always a sentence. The input can consist of several sentences, with a space between them. The parser produces a tree for each of them, and they are executed one by one. You don't need to write a rule for this. If you have different kinds of sentences, give each of them a rule for `s`:

```python
{"syn": "s() -> question()+'?'", "sem": lambda question: question},
{"syn": "s(C1) -> decl(C1)+'.'", "sem": lambda decl: decl},
```

Some things to keep in mind:

- An `s` inside another `s` is a part of that sentence, and not a sentence of its own.
- The category `text` is built in. You can't use it in a read grammar.
- If the sentences don't end with a period or a question mark, the parser can't always tell where a sentence ends. It prefers [as few sentences as possible](../techniques/parsing.md#few-sentences).
- `get_output` only gives the output of the last sentence. If the input has two questions, only the second answer is shown.

## Choose the best tree

A bigger grammar will produce more parse trees. The parser places the best tree up front, and the system uses that one. The trees are sorted by the number of sentences, then by boost, and then by [depth](../techniques/parsing.md#attach-nearby).

When you **just know** that one interpretation of a sentence should be preferred over the other, you can "boost" its rule, like this:

```python
{
    "syn": "s(E1) -> 'what' 'are' np(E1)+'?'",
},
{
    "syn": "s(E1, E2) -> 'what' 'are' 'the' noun(E1) 'of' np(E2)+'?'",
    "boost": 1
}
```

The sentence "What are the capitals of european cities?" is matched by both rules, but the second one is more specific and should be preferred. Therefore it is boosted. The default boost value is 0. The boosts of all rules in a tree are added up.

If this is not sufficient, replace the heuristics by your own: a class with a method `sort_trees`, that receives the trees and returns them in the right order. `BasicParseTreeSortHeuristics` is the default.

```python
parser.tree_sorter = MyParseTreeSortHeuristics()
```
