## todo

Create an interactive React application that shows the inner workings.

Zelfs al zeg ik dat farmers altijd male zijn, dan staat farmer(..) nog niet in de database om te checken.
Kan "him" nu niet meer resolven, omdat er niet bekend is dat the farmer een man is

function van $11 is None op het moment dat de Reference geresolved wordt, omdat die bij een hoger liggende node hoort

hoe kom ik (ook al weer) aan de dialog variabele die bij een child node hoort
sub:nominal(E1)
"He ($10) asked him ($11) where he was"
$11 mag niet naar $10 verwijzen, want $10 is een subject, en $11 is niet reflexief

he = farmer = he (!error)

SAME AS REFERENCE `entity:$10`, `person:John`
SAME AS REFERENCE `entity:$11`, `entity:$10`
SAME AS REFERENCE `entity:$14`, `entity:$10`

- the "he" (which is John) in "where he was", is not linked to John yet (it's a separate and unlinked entity `DLG:13`)
- onderscheid maken tussen syn subject en object, zodat je kunt kijken of the referent van de subject matched met die van de object
- if an object reference is not reflexive, it can't be the same as the subject

RESULTS [[`entity:$4`, `person:John`], [`entity:$5`, `entity:PA3`], [`person:John`, `person:John`], [`entity:$4`, `person:John`], [`entity:$4`, `person:John`], [`entity:PA1`, `entity:$9`], [`person:John`, `entity:$10`], [`entity:PA3`, `entity:$11`], [`entity:$10`, `person:John`], [`entity:$10`, `person:John`], [`entity:$11`, `person:John`], [`entity:$14`, `person:John`]]

waar komen die laatste 2 vandaan? John is the farmer !?

- problem: the entities are considered ambiguous, because there are multiple ids in the result
  - these ids are the same, but the algorithm doesn't know that

===

TestDeductionModule veel tests uitgeschakeld

- `resolve_constants` and `resolve_names` is now done in the executor. This should be done before the resolver.

Een list of atoms mag niet voor meerdere dingen gebruikt worden, de ene keer als tree de andere keer plat. Het type moet dan veranderen en dit type moet ook bekend zijn in de code.

- De SemanticComposer moet de unified semantics koppelen aan de parse tree nodes
  - heb ik nog niet gebruikt; is misschien nodig om definte references te resolven
  - de semantics die de reference gebruikt hebben een variabele nodig; is nu al een constante

- format parse tree with colors

- ik heb location aangepast zodat die entiteit er weer in terug komt.
- ik ben verward: in sommige write constructies komt location voor en in andere niet
  - in plans en goals kan location voorkomen (want die komen uit een inductie rule), maar in een action niet want die komt uit de input

- link an Atom to its Relation
- the "if" in write rules should be in the form of a dsl rule

===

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
- sommige identifiers voor locations zijn variabelen voor location atoms; dat werkt niet goed
- have the pronouns been resolved completely?
- store both the plans and the plan-ids in the goal (etc), to make reasoning about them easier
- I will need to create a temporary (within sentence) node set and a more permanent (within dialog) node set.
  - or: add_node does not add to nodes list?
- explain: bij het matchen: zowel vraag als explanation omzetten in platte query
- he/him => male (semantics)

later

- node 9 is not needed
- node 4 doesn't say anything about using a vehicle, like in PAM's example
- `DLG11` must be replaced by `where he was` (?) same for all variables: pass them over at inference
- node 2 has action 0 => this follows logically from the implementation. "lost" is not part of the objects in pages 304/305
- 'John is lost' is now a kind of "plan" with a goal (attempt)

SAME AS C2, `entity:PA1`
SAME AS DLG3, `person:John`
SAME AS L1, `entity:PA2`
SAME AS C2, `entity:PA1`
SAME AS DLG9, `person:John`

- change license
- PAM next test
- document all influences on the library
- start on SHRDLU
- study Preform / Inform https://ganelson.github.io/inform/words-module/4-ap.html

- not(last_output(T)) means: no output has been produced yet => elk aantal parameters?
- maak van "if" een parsable string
- the fact induction doesn't work
- research: denk na over onderscheid tabel / Relation / columns; note: borders (id1, id2) en (id2, id1)
- make sure the reified constructs are stored in a dialog-specific store (how? is an open question)
- inject solver in BasicGenerator
- with_context

- neem in de Relation op welke parameter de unieke id bevat
  - check op deze parameter in extract_determiner_arguments (`arguments[0]`)

## Modify entity

Use `withX` to create a copy of an entity; don't use the constructor to copy, because it doesn't take into account future changes.

## Parse trees

Add the gamma node to the resulting parse tree. This helps to process the tree, as the root node doesn't need to be treated differently. For example in creating a textual representation. A recursive function can then be applied to all consequents, in stead of the antecedent. Consequents have some attributes (function) that can only be used properly when its sibling nodes are near .

## Pronouns

update saliency when

- reading an utterance: subject, object iobj
- writing an utterance
- updating saliency should only done for entities in verbs
- also: use the syntactive subject, not the semantic subject

## Breaking out of toy worlds

Create a system that combines multiple systems and proves that it can't just deal with a single toy world.

## PAM

- the `match` in `relate` matches perhaps by accident: I thought I had to bind the consequent, then replace the constants by variables. But omitting both seems to have the same effect. check this
- create links between goals in both the predict and the inference phase

## Same as

- matching van geneste structuren zal nog niet werken omdat same_as niet aan nesting doet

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

## DSL parser

Proper error messages with line numbers.

## Agreement

Create an example to show that agreement can be implemented.

## Relation arguments

Create proper Argument objects for the Relation

## same as

- Same as now assumes that the identifiers are unique in the whole domain, while in practise they're only unique within the relation.
- Find id arguments in stead of arguments named "id"
- Id's are now presumed integers, while stored as text

## dialog or LTM

When we `store` a structure, is that in dialog or LTM? Should that be decidable from the application?

## PAM

- de deducties van PAM moeten een mate van onzekerheid hebben; het zijn geen zekerheden; hoe streep je hypothesen af?

- Is de molecule structuur van zinnen nuttig (essentieel) voor PAM? Probeer hier achter te komen.

## AMR and other structures

- to query an amr, quantify it; the atoms then become "quantified"
- to state a rule, turn it into a structure that can be queried, and store it
- to state a goal, leave the amr as is
- to command an amr, leave the command as is, but quantify the argument(s) and perform the command

## input-only variables

From `results.py`:

    # todo: maybe declare properly
    #
    if isinstance(result_arg, Variable):
        raise Exception(
            f"Result of '{predicate}' contains a variable: {result}"
        )

## context

Work out context in inference rules:

- syntax: `name{ rule. rule. }`
- application: the rules must only be applied when context name is active

## scoped

`scoped` used to result in no new variables. This has changed. Now it does. And the tests still pass. And this has advantages, but maybe also disadvantages. Create a new predicate that explicitly exposes variables? Change the name of `scoped` to `execute`?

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
