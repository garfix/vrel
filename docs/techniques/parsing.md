# Parsing

> John loves Mary.

Before the meaning of a sentence can be composed, its structure must be known: "loves Mary" is a phrase, and "John loves" is not. **Parsing** finds this structure with the rules of a grammar. The result is a **parse tree**. An ambiguous sentence has several.

This page describes how the trees are found, and how the best one is chosen. How to write a grammar is described in the tutorial [Parsing](../tutorial/parsing.md).

## Rules

1. **Characters**. The input of the parser is a sequence of characters. Words and their parts are found by the grammar, just like phrases.
2. **One grammar**. Phrases, words and idioms are described by the same kind of rule. There is no separate lexicon.
3. **Expectation**. A rule is only tried at a position in the text where its result is expected.
4. **Look-ahead**. A rule that needs a word is only tried if that word is there.
5. **All trees**. All structures that the grammar allows are found. Only then the best one is chosen.
6. **Sentences**. A text consists of one or more sentences. If there is a choice, it has as few as possible.
7. **Known words first**. A tree with fewer guessed words is better.
8. **Attach nearby**. A phrase that can modify several others, preferably modifies the nearest one.

## The grammar

A **rewrite rule** tells which parts a phrase can consist of. This is a grammar for the example:

    s -> np vp
    vp -> verb np
    np -> proper_noun
    proper_noun -> 'john'
    proper_noun -> 'mary'
    verb -> 'loves'

A sentence always has the category `s`. The parser rewrites it until only words are left:

```
s
+- np
|  +- proper_noun 'John'
+- vp
   +- verb 'loves'
   +- np
      +- proper_noun 'Mary'
```

These rules are not the only ones possible. Linguistic frameworks have many ways of decomposing a sentence. This library uses some constructs of [X-bar theory](https://en.wikipedia.org/wiki/X-bar_theory), and creates semantic structures not unlike those of [dependency grammar](https://en.wikipedia.org/wiki/Dependency_grammar). But the rules at the level of the sentence are purely pragmatic. They extract the information that is needed to act on the sentence. So a rule can even look like this, a construction that no mainstream grammar would approve of:

    s -> 'what' 'is' aggregate 'each' nbar '?'

### Text

The input of the parser is a **text**: a story, or just a single question. Two rules are built in, and don't belong to the grammar of a language:

    text -> s
    text -> s text

The parser actually starts with the category `text`. Each `s` directly below it is a sentence. It has a meaning of its own, and can be executed. An `s` inside another `s`, like a clause, is just a phrase.

### Characters

Many parsers use a **tokenizer** first, that breaks up the sentence into words. The words can then not be analyzed any further by the grammar. Another component is needed for **morphology**: that "cats" consists of "cat" and "s".

Here the parser works with characters, so the same rules can be used inside a word (`+` means: without a space):

    noun -> noun + 's'

The space between two words is a part of the rule as well.

### Words

A **lexicon** is a collection of the words of a language, with their meanings. Here it is a part of the grammar: each word has a rule. This makes it easy to add an **idiom**, a group of words with a meaning of its own. It is a rule with several words:

    noun -> 'liquor' 'store'

Not all words can be listed. Names, for example, are matched by a **regular expression** that accepts any word:

    proper_noun -> /\w+/

This is a guess: any word could be a name.

## The chart

The trees are found with **Earley's algorithm**. It reads the text from left to right, and keeps a **chart**: everything that has been found or is expected up to now. An entry in the chart is called a **state**. It is a rule with a dot, that shows how much of the rule has been found, and the part of the text that this covers. This state says that "John" is a complete np, and that a vp is needed to complete the sentence:

    s -> np • vp        "John "

There are three ways to add states:

| Step         | When                        | Result                                                                  |
| ------------ | --------------------------- | ----------------------------------------------------------------------- |
| **Predict**  | a state needs a category    | add the rules for this category, with the dot at the start              |
| **Scan**     | a state needs a word        | add the word as a complete state, if it is in the text at this position |
| **Complete** | a state is complete         | move the dot in all states that were waiting for it                     |

For "John loves Mary" it goes like this. The spaces are left out:

| Position | Step     | States                                              |
| -------- | -------- | --------------------------------------------------- |
| start    | predict  | `s -> • np vp`, `np -> • proper_noun`, `proper_noun -> • 'john'` |
| John     | scan     | `'john'`                                            |
|          | complete | `proper_noun -> 'john' •`, `np -> proper_noun •`, `s -> np • vp` |
|          | predict  | `vp -> • verb np`, `verb -> • 'loves'`              |
| loves    | scan     | `'loves'`                                           |
|          | complete | `verb -> 'loves' •`, `vp -> verb • np`              |
|          | predict  | `np -> • proper_noun`, `proper_noun -> • 'mary'`    |
| Mary     | scan     | `'mary'`                                            |
|          | complete | `proper_noun -> 'mary' •`, `np -> proper_noun •`, `vp -> verb np •`, `s -> np vp •` |

The sentence is accepted, because there is a complete `s` that covers the whole text. The states for `text` are left out here.

A state is added only once. That is why the algorithm can handle a **left-recursive** rule like `nbar -> nbar pp`, that starts with its own category. It would send a simple top-down parser into an infinite loop. And a phrase that is a part of several structures, is analyzed just once.

### Look-ahead

Because the lexicon is a part of the grammar, each noun has a rule. When a noun is expected, all of these are predicted, and all but a few fail immediately. So before a state is added that needs a word, the parser checks if this word is there. This is why `proper_noun -> • 'mary'` is missing at the start of the example.

The check applies to all states, not just to the predicted ones. The expression `/\w+/` matches "John", but also "J", "Jo" and "Joh", because the word may have to be split. After "Jo" a space is needed. It isn't there, so the analysis stops.

### Unknown words

If there is no complete `text`, the input is not understood. The chart tells how far the parser got. In "John hates Mary" the last thing that was completed is "John", so the problem is at "hates".

## The trees

The chart contains all complete phrases. The trees are built from it from top to bottom. Start with the `text` that covers the whole input, and find the complete states that can be its parts. Do the same for each of these parts. If there are several ways to do this, each one gives a different tree.

## The best tree

A grammar of some size finds many trees for a sentence, and most of these are meaningless to a human reader. The trees are placed in order, and the first one is used.

### Few sentences

Usually a period or a question mark tells where a sentence ends. Without these, a text can sometimes be read as a single sentence, or as several: "John sleeps Mary walks". The tree with the fewest sentences comes first. This is more important than the preferred rules and the depth of the tree, that are described below.

### Known words first

A regular expression for names matches any word, so "cat" could be a name as well as a noun. Such guesses are responsible for most of the ambiguity. Therefore, while the trees are built, only the ones with the least number of regular expressions are kept. A word is only taken for a name if that's needed to understand the sentence.

### Preferred rules

Sometimes it is just known that one rule should be preferred over another one, because it is more specific. The writer of the grammar can **boost** this rule. The tree with the highest total comes first.

### Attach nearby

> What are the continents no country in which contains more than two cities whose population exceeds 1 million?

The clause that starts with "whose" can modify "the continents" or "two cities":

```text
What are the continents
             + no country in which contains more than two cities
             + whose population exceeds 1 million?

What are the continents
             + no country in which contains more than two cities
                                                       + whose population exceeds 1 million?
```

The second one is more likely, because "two cities" is nearer. In this tree the clause is a part of a phrase that is itself deep inside the tree. So the nearest attachment usually gives the deepest tree, and the trees with the same boost are sorted by depth.

## Other ways

**A tokenizer and a lexicon**. The words are looked up first, and the parser only sees their categories. The chart is smaller, because it has a position for each word, and not for each character. But it takes separate components for words, their parts, and idioms, and these can't use what the parser expects.

**Bottom-up parsing**. Start with the words, and combine them to ever larger phrases. This also finds phrases that can't be a part of the sentence at that position.

**Probabilities**. A statistical parser learns from a large set of example trees which rules are used most, and chooses the most likely tree. This gives a better choice than the few preferences described here. But it needs these examples, and it can't explain its choice by anything else than numbers.

## Limitations

- **Depth is an approximation**. If the modifier is short, the trees may have the same depth. In "the brother of the actress who sings", this depends on how deep the rules for "who sings" are.
- **Only form**. The preferences don't look at the meaning of the words, or at the story. In "the owner of the bicycle who left", the nearest noun is the bicycle, but bicycles don't leave.
- **All trees are built**. The chart is compact, but the number of trees can grow very fast with the length of the sentence.
- **Depth of a text**. The trees are compared for the whole text. If it has several sentences, the depth is that of the deepest one. So an ambiguity in another sentence may not be noticed.
- **Equal trees**. If two trees are equally good, their order depends on the order in which the states were added. This has no linguistic meaning.
- **No errors allowed**. A sentence that is not completely covered by the grammar, is not understood at all.

## Relation to the literature

**The algorithm**. This is the algorithm of Earley (1970), in the form that is given by Jurafsky and Martin (2000). The differences are that it works with characters, that words are a part of the grammar, and that look-ahead is used. Jurafsky and Martin treat the categories of words, like noun, separately from the other ones.

**Look-ahead**. Earley proposed it for the completion step. Later authors preferred to use it for the prediction step, or doubted that it is useful at all; Aycock and Horspool (2002) give a short history. Here it is very useful, because of the lexicon in the grammar.

**Characters**. Parsing without a tokenizer is known as **scannerless parsing**, and is used for programming languages. Visser (1997) names the same advantage: whether some text is a word, is decided by its context. He also describes the price: a grammar for characters is more ambiguous, and needs extra rules to choose. Two of his are "prefer keywords", and "prefer the longest match". The first resembles the preference for known words. The second is not used here, because it would exclude the analysis of "cats" as "cat" and "s".

**Attach nearby**. This is a well-known preference of human readers. Kimball (1973) called it **right association**, and Frazier (1978) **late closure**: attach new words to the phrase that is being processed, if possible. It isn't the only factor. Cuetos and Mitchell (1988) found that readers of Spanish prefer the _first_ noun in sentences like "the journalist interviewed the daughter of the colonel who had had the accident", while readers of English prefer the nearest one. Gibson et al. (1996) argue that the preference for the nearest phrase is universal, but that it competes with another one. Using the depth of the tree for this is our own simplification.

**All trees**. The literature above is about how people read: word by word, and with an early choice, that they sometimes have to take back. This technique doesn't describe that process. It finds all structures first, and only uses the preferences to put them in order.

## References

- Aycock, J. and Horspool, R. N. (2002). [Practical Earley Parsing](https://webhome.cs.uvic.ca/~nigelh/Publications/PracticalEarleyParsing.pdf). _The Computer Journal_ 45.
- Cuetos, F. and Mitchell, D. C. (1988). Cross-linguistic differences in parsing: restrictions on the use of the Late Closure strategy in Spanish. _Cognition_ 30, 73-105.
- Earley, J. (1970). An efficient context-free parsing algorithm. _Communications of the ACM_ 13(2), 94-102.
- Frazier, L. (1978). _On comprehending sentences: Syntactic parsing strategies_. PhD thesis, University of Connecticut.
- Gibson, E., Pearlmutter, N., Canseco-Gonzalez, E. and Hickok, G. (1996). [Recency preference in the human sentence processing mechanism](https://www.reed.edu/psychology/scalp/assets/journal-articles/Gibson_etal1996_Cog.pdf). _Cognition_ 59, 23-59.
- Jurafsky, D. and Martin, J. H. (2000). _Speech and Language Processing_. Prentice Hall.
- Kimball, J. (1973). Seven principles of surface structure parsing in natural language. _Cognition_ 2, 15-47.
- Visser, E. (1997). [Scannerless Generalized-LR Parsing](https://eelcovisser.org/publications/1997/Visser97-SGLR.pdf). Technical Report P9707, University of Amsterdam.
