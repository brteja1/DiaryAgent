# Specification consistency review

Version: 1.2. Date: 12 December 2026.

## Assessment

The selected finite models have permitted outcomes for each declared input. The checker also reproduces historical conflicts. This result does not show global consistency or full implementation conformance.

D-13 removes model calls from the application. External agent skills supply optional proposals and answers. The application keeps the last body unchanged. Prior guarantees for unique targets, specified spans, user-approved tags, TODO selection, and recovery stay applicable.

## Historical findings and current decisions

| Check | Historical problem | Current requirement |
| --- | --- | --- |
| SC-01 | Same last text conflicted with mandatory date changes during storage. | CAP-06/13 puts proposed changes before acceptance. Storage keeps the last body. |
| SC-02 | Nonempty input conflicted with automatic duplicate omission. | CAP-12 permits duplicate last text. Agent omissions need proposal acceptance. |
| SC-03 | The former model-task inventories disagreed. | D-13 removes the runtime inventory. AGENT-01–03 defines external aid. |
| SC-04 | An empty list represented the two cancellation and accepted empty tags. | TAG-07 gives separate results. |
| SC-05 | Filename order differed from calendar order. | DATA-06 and VIEW-03 use correctly parsed dates. |
| SC-06 | A near-match relation was not transitive. | CAP-11 and TODO-04–06 keep similarity advisory. |
| SC-07 | Duplicate headings gave one ID multiple targets. | DATA-08 blocks ambiguous targeted changes. |
| SC-08 | File reconstruction could change unrelated bytes. | VIEW-08/09 uses specified spans and keeps other bytes. |
| SC-09 | An optional backend path conflicted with mandatory HTFS. | DEP-01/02 uses only the pinned backend. |
| SC-10 | Failure reports did not distinguish content and metadata outcomes. | PERSIST-01–05 records intent and permits metadata-only retry. |
| SC-11 | Raw metadata was not the same as validated generated metadata. | TODO-08 keeps raw values and reports validation status. |
| SC-12 | Unattended or stale selections could change unintended tasks. | TODO-03/09/10 guards selection and affected-file snapshots. |

These rows describe resolved requirement decisions. They do not assert that each runtime path has a test. The current runtime assessment is in the separate conformance review.

## D-13 change assessment

The change removes the built-in rewrite, similarity, answer, tag-suggestion, and tag-translation tasks. It removes model options and model configuration effects. These removals are approved scope changes, not preserved guarantees.

The change keeps supplied last text, dates, section identity, byte preservation, user-approved mutation control, and recorded recovery. New requirements cover external skills and isolated installation. A tag resource must belong to the configured diary boundary. Interactive capture shows its tag target before the prompt.

The independent finite checks cover consent and append outcomes. Runtime tests cover text equality for terminal and unattended capture, removed CLI actions, and foreign-resource rejection. Skill inspection covers proposal acceptance and source references. No executed check shows live agent compliance for all conversations.

## Language and evidence limits

[STE.md](STE.md) records the language reference and technical terms. The review uses the official dictionary and grammar rules. A word count alone cannot show language conformance.

`evidence.json` records the finite checker output and source hashes. Source changes make earlier evidence stale. The conformance mapping records application observations independently. No theorem witness, universal refinement result, durability proof, or concurrency proof is supplied.

AGENT-04 (specification 1.2) adds a file-based CLI helper. Its byte-preservation and acceptance rules retain CAP-10 and AGENT-02. The no-retry rule retains PERSIST-02. Input validation happens before capture; the day is resolved once. Empty input has an explicit no-change outcome. This is a scoped editorial consistency argument, not a new solver or finite-model result. Helper runtime evidence is in the capture-helper task record.
