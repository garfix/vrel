# CLAUDE.md

Guidance for Claude Code (claude.ai/code) in this repository.

## The project

Vrel is currently an experimental, rule-based library for natural language understanding and execution, in Python (>= 3.10). It replicates classic systems (Chat-80, SIR, PAM, ...) on top of a single shared engine.

Its primary aim is to a comprehensive yet elegant set of techniques that processes a wide range of human language input (questions, command, declarative information, etc) in a rule-based-only way. The order of priorities, from high to low is:

1. The language-processing **techniques**, algorithms, concepts and data structures themselves. They should be elegant (short and simple), comprehensive (cover a wide area of linguistic phenomena), and easy to understand by both linguist and software developer. The implementation should be portable to any other major current programming language. The techniques should be simple, authoritative and not contain any quirks. These will be described in the section `techniques`. Treat the techniques as scientific theory, someday to be published in book-form and used as university-level class-room material.
2. The techniques and the data they use should be explainable (as folk psychological explanations built the way humans reason); with explicit beliefs, desires, plans, goals and intentions.
3. The techniques must match state of the art relevant scientific knowledge, but as this knowledge is incomplete and does not form a coherent body, our current technique may differ from scientific knowledge as needed. Add the most relevant literature references for any technique and point out similarities and differences.
4. The library-specific code. This library is just a reference implementation of the techniques. It should serve as an example of how the techniques may be combined. Simple and elegant is key. Keep the code simple to read, no fancy Python-specific structures if possible.
5. Run all tests successfully. Both unit tests and integration tests.

## Before you start

- Read the latest entries (at the top) of `docs/2026-remarks.md`, the development journal, before a non-trivial design change.
- The next project is Terry Winograd's SHDLU, which has already had an alternative implementation, and which involves getting the following dialog right: /home/patrick/Public/go/nli-go/resources/blocks/test/test1.yml

## Rules

- Discuss a design change before writing the code. Name the alternatives, and recommend one.
- Prefer one concept that covers several cases over a separate solution for each case.
- After a change, run all tests, and update the pages in `docs/tutorial/` that describe the changed behavior.
- Mention shortcomings and unused code that you come across, but don't change them without asking.
- Don't commit, and don't edit the journal (`docs/2026-remarks.md`), unless asked.

## Commands

```sh
python3 -m venv venv
. venv/bin/activate
pip install -e . pytest

pytest                                    # all unit and integration tests
pytest tests/unit/CoreModule_test.py      # a single file
```

## Architecture

    text → Parser → Composer → Executor → Generator → text

`BasicSystem` connects these stages:

- **Parser** (`processor/parser/`): an Earley parser. The rules of the read grammar contain the semantics (`sem`) that produce atoms.
- **Composer** (`processor/semantic_composer/`): combines the semantics of a parse tree into a list of atoms.
- **Executor** (`processor/semantic_executor/`): resolves names and executes the atoms with the solver. The application's intents call `out` to store the output.
- **Generator** (`core/BasicGenerator.py`): turns the stored output into text, using a write grammar.

The engine below these stages:

- **Atom** (`entity/Atom.py`): a predicate with arguments, and optional modifiers. Arguments can be lists of atoms. See `docs/atom.md`.
- **Solver** (`core/Solver.py`): finds the variable bindings for a list of atoms. It combines the results of all modules that define the predicate.
- **Model** (`core/Model.py`): a collection of modules, and the dialog context.
- **Module** (`module/`): defines relations. A relation connects a predicate to a query function and/or a write function. New domains, predicates and data sources are added as modules.

A query function receives `(arguments, context)` and returns a list of rows, with one value for each argument. `CoreModule` contains the built-in predicates, and is the best example.

Other important modules:

- `DeductionModule`: Prolog-like rules, from `.pl` files
- `InductionModule`: analysis of goals and plans in stories. See `docs/tutorial/plan-analysis.md`.
- `SameAsModule`: treats different ids as the same entity
- `PronounModule`: resolves pronouns, and checks if they can be generated. See `docs/techniques/pronouns.md` (theory) and `docs/tutorial/pronouns.md` (use).

## Applications

Each directory in `tests/integration/` is a complete application, and serves both as an example and as a regression test:

- `read_grammar.py`, `write_grammar.py`: the grammars
- `*.pl`: intents and other rules
- `*Module.py`: the relations of the domain
- `test.py`: creates the system, and checks a dialog with `DialogTester`

`start` is the simplest one, and is explained in `docs/tutorial/get-started.md`. A new application needs an `__init__.py`, and imports its own files with relative imports (`from .read_grammar import ...`).
