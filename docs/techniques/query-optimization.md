# Query optimization

> Which countries bordering the Mediterranean border Asian countries?

The meaning of a question is a list of atoms. An answer is found by looking for values of the variables that make all atoms true. The order of the atoms has no influence on the answer, but it does on the time it takes to find it. People don't check each country of the world for this question. They start with the countries around the Mediterranean, and forget about a country as soon as they find one Asian neighbor.

This page describes how to rewrite a question, so that it is answered in such a sensible way. The technique was developed by David H. D. Warren for the Chat-80 system.

## Rules

1. **Few first**. Continue with the atom that has the fewest expected results.
2. **Known values**. The more values of an atom are known, the fewer results it has.
3. **Tests last**. An atom that can only check values, waits until these are known.
4. **Independent parts**. Parts of the question that have no unknown variables in common, are solved separately.
5. **Existence**. If the values of a part are not needed anywhere else, it only matters if there are any.

Rules 1 to 3 determine the order of the atoms, rules 4 and 5 their structure.

## The problem

The words of the sentence determine the order of the atoms. `C` is the country that is asked for, `X` is its Asian neighbor:

    country(C), borders(C, mediterranean), country(X), asian(X), borders(C, X)

The atoms are solved from left to right. The first one yields all 150 countries. The second one keeps the 20 or so that border the Mediterranean. The third atom then combines each of these with all countries in the world, which gives 20 * 150 = 3000 combinations. In a longer question this happens many times over, and the number of combinations explodes. In the right order, only the 90 or so borders of the Mediterranean countries need to be checked.

## Order

The number of results of an atom is estimated from two properties of its relation:

- the **size** of the relation: the number of facts
- the size of each **argument**: the number of different values it can have

Take `borders`. It has 900 facts, and each argument can be one of 180 countries, oceans and seas. If nothing is known, there are 900 results. If one argument is known, 900 / 180 = 5 results are expected: a country has 5 neighbors on average. If both are known, it is 900 / 180 / 180 = 1/36. The atom is then a test, that most combinations will fail. So the expected number of results, the **cost** of an atom, is

    cost = size of the relation / the sizes of all arguments that are known

An argument is known if it is a value, like `mediterranean`, or a variable that occurs in an atom that has been placed already.

The order is determined step by step. Calculate the cost of all atoms, and take the cheapest one. If several atoms have the same cost, it doesn't matter which one is taken. Its variables are known from now on. Then calculate the costs of the remaining atoms again. The other relations in the example are `country`, with 150 facts, and `asian`, with 100. Their argument has 300 different values, because other things than countries can be tried as well:

| Step | `country(C)` | `borders(C, med.)` | `country(X)` | `asian(X)` | `borders(C, X)` | Now known |
| ---- | ------------ | ------------------ | ------------ | ---------- | --------------- | --------- |
| 1    | 150          | **5**              | 150          | 100        | 900             | `C`       |
| 2    | **1/2**      |                    | 150          | 100        | 5               | `C`       |
| 3    |              |                    | 150          | 100        | **5**           | `C`, `X`  |
| 4    |              |                    | 1/2          | **1/3**    |                 | `C`, `X`  |
| 5    |              |                    | **1/2**      |            |                 | `C`, `X`  |

This gives the new order:

    borders(C, mediterranean), country(C), borders(C, X), asian(X), country(X)

An atom like `X > 1000000` is not a relation with facts. It can't produce values, it can only check them. The cost of such an atom is infinite, so it is placed last (rule 3). If there are more of these, they stay in their original order. This is not just faster. Without it, `X` could still be unknown when the atom is solved, and it would fail.

The atoms can contain other lists of atoms, for example in "not" or "how many". These lists are ordered in the same way. The variables that are known outside of the list, are also known inside.

## Independent parts

There is a second problem, that no order can solve. In the example above, Turkey is found four times, because it borders four Asian countries. In other questions it is much worse:

> What is the ocean that borders African countries and that borders Asian countries?

    ocean(O), borders(O, X), african(X), country(X), borders(O, Y), asian(Y), country(Y)

The ocean borders many African countries. For each of these, all of its Asian countries are looked up again. That is a waste of time, because `X` and `Y` have nothing to do with each other. As soon as `O` is known, there are two separate questions: does it border an African country, and does it border an Asian country?

These parts can be found by looking at the variables. Take the first atom, and assume that its variables are known. Two of the remaining atoms belong together if they share an unknown variable, directly or via other atoms. This divides the atoms into groups:

    borders(O, X), african(X), country(X)
    borders(O, Y), asian(Y), country(Y)

The question asks for `O`, and not for `X` or `Y`. So each group can be put in a `scope`. This solves the atoms inside, but only tells if there is a result (rule 5):

    ocean(O),
    scope(borders(O, X), african(X), country(X)),
    scope(borders(O, Y), asian(Y), country(Y))

Then do the same for the atoms inside each scope. When `borders(O, X)` has been solved, `X` is known, and `african(X)` and `country(X)` are independent tests:

    scope(borders(O, X), scope(african(X)), scope(country(X)))

A group with a variable that is asked for, can't be put in a scope, because its values would be lost. These atoms stay where they are.

## Order first

The two steps must be done in this order. The groups depend on which variables are known, and that depends on the order of the atoms. The second step keeps the order of the atoms within each group.

## The effect

These are the numbers of queries to the database for some questions of the Chat-80 dialog, in this library:

| Question                                                                            | Not optimized | Order | Independent parts | Both  |
| ----------------------------------------------------------------------------------- | ------------- | ----- | ----------------- | ----- |
| What are the capitals of the countries bordering the Baltic?                        | 470           | 24    | 470               | 24    |
| What is the ocean that borders African countries and that borders Asian countries?  | 3149          | 3149  | 431               | 431   |
| What are the continents no country in which contains more than two cities whose population exceeds 1 million? | 25675 | 5935 | 25675 | 5935 |
| Which country bordering the Mediterranean borders a country that is bordered by a country whose population exceeds the population of India? | fails | 929 | fails | 929 |

Each step helps other questions. Many simple questions don't need either of them. The last question fails if the atoms are not ordered, because the populations are compared before they are known.

## Limitations

- **All results of a scope**. A scope only tells if there is a result, but it looks for all of them. It could stop at the first one.
- **Asked for, but not first**. If the variable that is asked for is not in the first atom, the group that it belongs to is not divided any further, although that may be possible later on.
- **Nested atoms**. The independent parts are only looked for at the top level, and not in the lists of atoms inside an atom.
- **Not and how many**. An atom that contains other atoms always comes after the ones that are looked up. Sometimes it is better to start with it. For "Which countries border two seas?", it is best to look for the borders of the few seas first, instead of trying all countries.
- **Averages**. The cost assumes that all values are equally common, and that arguments are independent. In reality, Russia has many neighbors, and Iceland has none.
- **One step at a time**. Taking the cheapest atom now, doesn't always give the cheapest question as a whole.
- **Actions**. The technique is only meant for questions. For an atom that changes something, like `store`, it matters how often and in which order it is executed.

## Relation to the literature

**Chat-80**. Warren (1981) describes the technique, and Warren and Pereira (1982) give a summary. Both examples on this page are Warren's, with his numbers, and the results have the same order and the same independent parts as his. He reports that many questions would take several minutes or more without this technique, and less than a second with it.

There are some differences. Warren marks an _independent subproblem_ with braces, and stops looking when it has one result. In this library a scope looks for all results. Warren also has better estimates for atoms that contain other atoms. "Not" has an infinite cost as long as it has unknown variables, but not after that. A set, as in "two seas", costs as much as the cheapest atom inside it. In this library these atoms simply come last.

The source code of [Chat-80](https://github.com/JanWielemaker/chat80) uses logarithms of the sizes, so they are subtracted and not divided. This library uses the sizes themselves, and the application may give a rough order of magnitude, like 100 or 1000. Finally, in Chat-80 the two steps are combined: after each atom, the rest is divided into independent parts, and each part is ordered by itself. So it doesn't have the second limitation.

**Databases**. Warren compares this to the query optimization of relational databases, and finds that the strategy of System R (Selinger et al., 1979) is very similar. It estimates the number of results in almost the same way. But System R tries to compare all orders, which takes a time that is exponential in the length of the question. Chat-80 just makes a best guess at each step, and Warren found that good enough. He didn't find the independent parts in any of the database systems that he looked at.

**Why logic**. Warren and Pereira point out that this is only possible because the meaning of a sentence is expressed in logic. In a system where the meaning of each word is a procedure, that can be executed in just one way, there is nothing to rearrange.

## References

- Selinger, P. G., Astrahan, M. M., Chamberlin, D. D., Lorie, R. A. and Price, T. G. (1979). [Access Path Selection in a Relational Database Management System](https://courses.cs.duke.edu/fall19/compsci516/Papers/selinger.pdf). _Proceedings of the ACM SIGMOD International Conference on Management of Data_.
- Warren, D. H. D. (1981). [Efficient Processing of Interactive Relational Database Queries Expressed in Logic](https://vldb.org/dblp/db/conf/vldb/Warren81.html). _Proceedings of the 7th International Conference on Very Large Data Bases_, 272-281.
- Warren, D. H. D. and Pereira, F. C. N. (1982). [An Efficient Easily Adaptable System for Interpreting Natural Language Queries](https://aclanthology.org/J82-3002/). _American Journal of Computational Linguistics_ 8(3-4), 110-122.
