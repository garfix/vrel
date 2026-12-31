## todo

In composition.md when comparing this grammar, also provide syntactic examples of how it compares to other systems, to express the simplicity.

Create an interactive React application that shows the inner workings.

- `resolve_constants` and `resolve_names` is now done in the executor. This should be done before the resolver.

Een list of atoms mag niet voor meerdere dingen gebruikt worden, de ene keer als tree de andere keer plat. Het type moet dan veranderen en dit type moet ook bekend zijn in de code.

- De SemanticComposer moet de unified semantics koppelen aan de parse tree nodes
  - heb ik nog niet gebruikt; is misschien nodig om definte references te resolven
  - de semantics die de reference gebruikt hebben een variabele nodig; is nu al een constante

- format parse tree with colors
- link an Atom to its Relation
- change license
- start on SHRDLU
- with_context

- neem in de Relation op welke parameter de unieke id bevat
  - check op deze parameter in extract_determiner_arguments (`arguments[0]`)

## Modify entity

Use `withX` to create a copy of an entity; don't use the constructor to copy, because it doesn't take into account future changes.

## Parse trees

Add the gamma node to the resulting parse tree. This helps to process the tree, as the root node doesn't need to be treated differently. For example in creating a textual representation. A recursive function can then be applied to all consequents, in stead of the antecedent. Consequents have some attributes (function) that can only be used properly when its sibling nodes are near .

## Breaking out of toy worlds

Create a system that combines multiple systems and proves that it can't just deal with a single toy world.

## API

- api: bv tk.keras.layers.Dense

## Context

- A word like "short" has no meaning by itself, only in the context of some other word.
- How to implement contexts? As some sort of a hierarchy?
- How to implement the current context? As a list, the last item of which is the recent context, and the others the fallback-context?
- Should there be enter-context / leave-context conditions? Have other systems done this?

## Customize

- PronounModule must have its data source as a parameter (which defaults to the current data source)

## Resolve name / constant

- Consider if resolve can (or should) be done as function, if so, or not, give a good reason.

## New relation function: command

Just an idea: next to `query_function` and `write_function`, create a `command_function` that allows the predicate to be executed as a command. There would be no need to create a separate predicate (like in nli-go) for commands.

## Plugin

If elegantly possible, create a plugin structure for Solver.

## Documenteer

De eerste argument van een atom moet zijn identifier variable zijn.
De volgorder van de modifiers van een atom doet ertoe als ze determiners hebben.

## Dialog and database

Make a distinction between dialog constants (short term) and database ids (long term)

## booleans

Create constants for true / false.

## remove sentence_categories

Is there an easier way?

## Infinite loop detection

If the executor comes into a loop, stop it, and print the looping commands.

Also, possibly, add an option to just skip and continue from a loop.

## Agreement

Create an example to show that agreement can be implemented.

## dialog or LTM

When we `store` a structure, is that in dialog or LTM? Should that be decidable from the application?

## PAM

- de deducties van PAM moeten een mate van onzekerheid hebben; het zijn geen zekerheden; hoe streep je hypothesen af?

- Is de molecule structuur van zinnen nuttig (essentieel) voor PAM? Probeer hier achter te komen.

## context

Work out context in inference rules:

- syntax: `name{ rule. rule. }`
- application: the rules must only be applied when context name is active

## multiple sentences

- the parser should always return multiple sentences, and there should be a better standard way on how to find different sentences

## inference to deduction

Everything called inference should be called deduction, to contrast it with induction.

## database

- use a db like Neo4j to store second order, modal, and time-based sentences

## module

- (?) add `common_query` and `common_write` to SomeModule to reduce code duplication
- $unification of 2 variables (both should be assigned a new anonymous variable. https://www.dai.ed.ac.uk/groups/ssp/bookpages/quickprolog/node12.html)

## isolation of independent parts

optimize isolate independent parts:

- is it possible to place the independent parts directly after the head atom? faster?
- isolate the list arguments of an atom (this is not done yet)
- but: don't use isolate independent parts for predicates like "store"

## MCP

Write an MCP server to make Vrel interact with an LLM.

## done

- OK (sort of) question: how does PAM create the dummy plan between two goals?
- OK should be able to introduce a new variable in the RHS
- OK Maak een Node klasse voor plans/goals/themes
- OK implement ... => Plan => ...
- OK make the chain more transparent (add a command?)
- OK add nodes in the try_rules function (but no link)
- OK should the nodes be added already? i didn't even implement check_init_req
- OK add links between nodes
- OK Add the plan to the chain
- OK implement check_init_req
- OK check the nodes of the sentence John.
- OK relate is not presented goals because only plans lead to goals (but not here)
- OK be_near is linked directly to know_loc, while the plan above it should be linked
- OK story actions should be added as actions to plans, not as plans
- OK ask plan should have a link to ask-as-action, but these links are only created when justify is done
- OK can the `known_links` be removed?
- OK link the third sentence

- remove bindings from ExecutionContext?

* $unification
* replace SimpleResponder by BasicGenerator
* learn_grammar_rule
* directly execute code
* characters as tokens; exit tokenizer
* add ResultIterator
* can parsing be done faster?
* document parse tree sort heuristics
* chat-80 import csv
* optimize in-memory db
* import from csv
* can np's be implemented as atoms without find?
* optimize: reorder atoms
* inference engine
* create numbers based on a token
* create a context and pass it to each module function, in stead of the arguments which are mostly unused
* table select columns to display => intents as atoms?
* add units to scalar answers and floor floating point numbers in tables to integers
* can aggregates by simplified?
* importers based on hand-written grammar in stead of regex
* store type information with the variable in stead of an Instance?
* start using dialog variables in stead of sentence variables; it's hard to change them later
* pass variables to functions or None values?
* more access to in-between results of blocks
* added data sources for Postgres, MySQL, Sqlite3, Sparql
* simplify the responder
