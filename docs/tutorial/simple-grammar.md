# Simple grammar

Grammars are written as a list of Python dictionaries, one for each rule. This page is an overview of the notation. It is used for both the **read grammar** (see [parsing](parsing.md)) and the **write grammar** (see [generation](generation.md)).

```python
[
    {
        "syn": "s(C1) -> sub:np(E1) 'sees' obj:np(E2)+'.'",
        "sem": lambda np1, np2: Atom("see", C1, E1, E2).mod(np2).mod(np1),
    },
    {
        "syn": "np(E1) -> /\\w+/",
        "sem": lambda token: Atom("name", E1, token),
    },
]
```

## The syntax

The value of `syn` has the form `category -> parts`. It says that the category can be rewritten to these parts.

| Part                    | Example          | Meaning                                                |
| ----------------------- | ---------------- | ------------------------------------------------------ |
| category                | `np(E1)`         | is rewritten by another rule                           |
| category, no variables  | `copula()`       | the brackets are required                              |
| word                    | `'sees'`, `"it's"` | this exact text; use `\\'` for a quote within quotes |
| regular expression      | `/\\w+/`         | any text that matches; only for reading                |

A sentence starts with the category `s`.

**Variables** start with a capital. Within a rule, the same variable stands for the same entity. The names have no meaning outside the rule: `np(E2)` can be rewritten by a rule for `np(E1)`. The number of variables does matter: `vp(C1, E1)` and `vp(C1, E1, E2)` are different categories.

When reading, the case of the input is ignored. Words in a read grammar must therefore be written in lower case: `'I'` never matches.

## Between the parts

| Notation    | Reading                 | Writing  |
| ----------- | ----------------------- | -------- |
| `'a' 'b'`   | a space is required     | a space  |
| `'a'+'b'`   | no space is allowed     | no space |
| `'a'~'b'`   | a space is allowed      | a space  |

## Optional parts

A `?` makes a part optional.

- `'part' 'of'?` when reading, the word may be left out. When writing, the word is always written.
- `pp(E1)?` only for writing: the category is left out if none of its rules apply. The spaces around it remain.

## Syntactic functions

A label tells which function an entity has in the clause: subject (`sub`), object (`obj`), indirect object (`iobj`), oblique (`obl`: a participant with a preposition), or predicate (`pred`). They are used to resolve [pronouns](pronouns.md), and can be left out if you don't need that.

These are syntactic functions: they follow the form of the sentence, not its meaning. In a passive sentence, the subject is not the one who performs the action:

```python
{
    # The farmer was asked by John
    "syn": "s(C1) -> sub:np(E2) 'was' 'asked' 'by' obl:np(E1)",
    "sem": lambda np1, np2: Atom("ask", C1, E1, E2).mod(np2).mod(np1),
},
```

- **Before a category**: `sub:np(E1)`. This phrase is the subject. The function belongs to the first variable.
- **Before a variable**, only on the left-hand side: `infinitive(C1, sub:E1) -> 'to' vp(C1, E1)`. Within this phrase `E1` is the subject, but it is not mentioned here. In "John asked Mary to sing", Mary is the understood subject of "to sing".

A rule with a subject forms a clause. It can have only one subject; a second one raises an exception. Give a nested clause its own rule.

## The other keys

Next to `syn`, a rule can have these keys. Unknown keys are ignored, so check the spelling if a key has no effect.

| Key                            | Grammar | Purpose                                                               |
| ------------------------------ | ------- | --------------------------------------------------------------------- |
| `sem`                          | read    | the meaning of the phrase; required. See [composition](composition.md) |
| `ref`                          | read    | the phrase refers to another entity. See [pronouns](pronouns.md)      |
| `boost`                        | read    | prefer this rule over others. See [parsing](parsing.md)               |
| `if`                           | write   | the conditions for using the rule                                     |
| `format`, `combine`, `post`    | write   | change the resulting text. See [generation](generation.md)            |
| `list_element`, `list_combine` | write   | write a list of values. See [generation](generation.md)               |

The order of the rules matters in a write grammar: the first rule whose conditions match is used. In a read grammar all rules are tried.
