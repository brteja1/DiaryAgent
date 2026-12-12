# Language review

The language reference is [ASD-STE100 Issue 9](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf), January 2025.
The review date is 12 December 2026.

## Scope

The current documents are Specification.md, Requirements.md, MathematicalModel.md, and ConsistencyReview.md.
The review includes vocabulary, meaning, parts of speech, verb forms, active voice, noun groups, sentence length, paragraphs, and punctuation.
The reference includes Part 1 rules 1–8 and the dictionary in Part 2.

Procedural sentences have a limit of 20 words.
Descriptive sentences have a limit of 25 words.
A descriptive paragraph has a limit of six sentences.
A procedure gives one instruction per sentence.
The review uses the word-count rules of the standard.

The review keeps requirement IDs, conditions, error outcomes, and user control.
Code names, commands, paths, and literal data keep their spelling.
Historical documents keep their historical status.
They do not supply current requirements.

## Technical nouns

These terms refer to software and mathematical concepts.
Use them with these meanings.
Do not use a technical noun as a verb unless the technical-verb rules permit that use.

| Term or term group | Meaning in these documents |
| --- | --- |
| Application, runtime, CLI, entrypoint | The executable software, its execution environment, its command interface, and its start file |
| Configuration, environment, dependency, submodule | Software settings, execution context, required package, and pinned source dependency |
| Diary, capture, draft, proposal | Stored notes, note submission, editable input, and text for user acceptance |
| Markdown, UTF-8, Unicode, ASCII, byte | Content format, text encodings or character sets, and a data unit |
| File, directory, filename, path, boundary | Storage objects, their names, and the configured root limit |
| Section, heading, body, timestamp, section ID | Content units and their filename/timestamp identity |
| Metadata, tag, taxonomy, association, resource | Data about content, classification names, hierarchy, and stored links |
| TODO, checkbox, due date, priority | Task data and its status fields |
| Dialog, editor, viewer, toolbar, picker, cursor | Terminal interface components |
| Stdin, EOF, terminal, event loop, thread | Input channel, end marker, terminal device, and execution components |
| Query, expression, token, tokenizer, substring, excerpt | Search inputs, syntax, text units, and observations |
| Snapshot, fingerprint, intent, receipt, journal | Recorded source state and operation history |
| Mutation, retry, rollback, atomicity, durability, concurrency | State change, recovery operations, and storage guarantees |
| Model, carrier, state, transition, predicate, operation | Mathematical representations and their components |
| Equality, equivalence, relation, identity, order, set | Mathematical definitions with their usual subject-field meanings |
| Boolean, finite model, truth table, counterexample | Logic values and bounded mathematical observations |
| Precondition, postcondition, correctness, refinement, proof, witness | Formal obligations and proof concepts |
| Requirement, contract, specification, conformance, evidence | Software obligations, agreement with those obligations, and recorded support |
| Acceptance, cancellation, rejection, outcome, failure | User decisions and operation results |
| Skill, AI agent, backend, adapter, coordinator | External instructions and software components |

A glossary term does not add a product requirement.
The requirement clauses define the product behavior.

## Technical verbs

Computer processes use technical verbs where the dictionary alternative would change their meaning.
Examples are save, store, load, parse, filter, search, validate, install, download, and initialize.
The review applies rules 1.12 and 1.13 to these uses.
General prose uses approved alternatives where their meaning is suitable.
Examples are give, keep, make, and get.

## Evidence limits

The review is an implementing-agent review.
There is no independent language certification.
Sentence counts alone do not show conformance to the language standard.
Runtime tests and finite mathematical checks do not check all language rules.
A later edit needs a new language review.

The specification 1.2 extension adds AGENT-04. Its six sentences retain the earlier language limits. UTF-8 and NUL are technical data terms: UTF-8 is the file encoding; NUL is the zero code point, which a CLI argument cannot contain. This review does not certify compliance.
