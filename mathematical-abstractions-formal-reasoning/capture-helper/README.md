# Capture helper: rationale and evidence index

Baseline: b99d079. Authorized task: reusable supporting scripts for diary skills.
Read the parent PROJECT_MEMORY.md before changes. Selected skills: implementation-mapping, implementation-conformance, mathematical-tests, at /linuxdev/github/mathematical-abstractions/ai/skills/. Existing docs/conformance/mapping.json remains the implementation mapping. This standalone maintenance task does not create a second lifecycle ledger.

## DEC-H1 — approved file to existing CLI

AGENT-04 extends the existing contract without changing CAP-06/09/10, DATA-02/04/05 or persistence. A UTF-8 file supplies bytes, decoded once without newline conversion. The helper pins the resolved day before capture, invokes the CLI with an argument array and disconnected stdin, and never interpolates content in shell syntax. Consent stays in the skill, not a command-line flag. No new storage mutation API is introduced.

## ARG-H1 — observation and verification

The carrier is UTF-8 byte strings, optional preexisting day-file bytes, CLI outcomes, and observed post-file bytes. Equality is byte equality. For success, the post-file must keep the whole pre-file as a prefix and append one permitted timestamp frame followed by the entire supplied body and only the permitted terminal newline. The section reference comes from this observed frame, not the clock or a search for old matching content. An empty body must leave the day file unchanged. Failures give an uncertain result and no second invocation. Verification is sequential observation, not isolation from another writer. Same-length replacements and old duplicate bodies must not be mistaken for this append.

## Catalog lookup and mapping

Backend: agent_query.py selected-record interface in the mathematical-abstractions checkout. Executed: `python3 /linuxdev/github/mathematical-abstractions/scripts/agent_query.py node urn:csabs:operation/function-identity --view full`. Returned Function.identity, signature `id_A : A → A; id_A(x)=x`, description “Maps each value to itself.” Map A to decoded UTF-8 strings; subprocess argument construction must preserve this value, including CRLF, whitespace, metacharacters and Unicode. Non-UTF-8 data and NUL cannot be CLI arguments and must be rejected before mutation.

Executed: `python3 /linuxdev/github/mathematical-abstractions/scripts/agent_query.py node urn:csabs:operation/HoareTriple-basis-holds --view full`. Returned holds, signature `holds : Predicate×Command×Predicate→Prop`, description “Returns the partial-correctness assertion defined by terminating command executions.” Map precondition to approved valid UTF-8 input and accessible configured diary, command to one CLI capture, postcondition to a checked append or explicitly reported failure. This does not establish termination or power-loss durability. No required catalog gap was found. Date semantics and persistence remain delegated to existing reviewed core/CLI boundaries; no new calendar or recovery implementation is introduced.

## TEST-H1 — executable observations

See tests/test_capture_helper.py. Each test states the requirement, catalog claim and observed assertions. Tests use temporary diaries; production subprocess integration exercises the existing backend. Boundary cases cover literal special characters, CRLF/trailing newlines, backdated and relative day syntax, empty bodies, bad input, and failed/unverifiable capture without replay. This is finite runtime evidence, not a proof. Execution results are recorded here after checks run.

## Maintenance

Changes to scripts/capture_note.py, its test file, AGENT-04, or the two skills require mapping and focused test review. Run `rg -n 'DEC-H1|ARG-H1|TEST-H1' mathematical-abstractions-formal-reasoning/capture-helper/` for rationale. Earlier agent-skills ledger inputs are stale after this task; do not refresh its receipts without deliberate review. Live agent compliance, terminal rendering and writer isolation remain unchecked.

## Execution evidence — 12 December 2026

- `.venv/bin/python -m pytest -q tests/test_capture_helper.py`: 15 passed.
- Required existing regressions: 121 passed; combined suite: 136 passed (also executed by the conformance checker).
- `.venv/bin/python scripts/conformance/check_implementation.py --render-docs`: 79 obligations and 10 probes supported within their mapped scope. [Retained execution evidence](../../docs/conformance/evidence.json) includes full suite stdout and input hashes.
- `.venv/bin/python scripts/specification/check_consistency.py --output docs/specification/evidence.json`: expected historical conflicts reproduced and selected finite models passed. [Retained model evidence](../../docs/specification/evidence.json). This does not add a helper-specific independent finite model.
- Compile and `git diff --check` passed. Both updated skills passed `/home/raghub/.codex/skills/.system/skill-creator/scripts/quick_validate.py` with system Python. Initial project-venv validation failed because optional validator dependency PyYAML is absent there; no application dependency was added.
- The real subprocess test isolates its child HOME in a temporary fixture. No actual configured diary was used.

The helper delegates persistence and recovery. Approval enforcement in an external agent, platform-wide startup behavior, and concurrent mutation remain unchecked. Earlier agent-skills ledger receipts have not been refreshed and are historical.

## DEC-H2 — tag guidance maintenance

User requested concrete tag use in the skills after the capture helper was added. Selected implementation-conformance and its verification-maintenance workflow for this documentation-only change; entrypoints are at /linuxdev/github/mathematical-abstractions/ai/skills/. Relevant authorities: AGENT-01–04, TAG-01–07, SEARCH-01–06 and PERSIST-01–05. No runtime or contract change, new mathematical claim, catalog query or new test is needed. Existing catalog interpretations are unchanged; this record is the task-local impact log.

The two skills now require taxonomy inspection, a small relevant tag proposal outside the note body, explicit authorization, additive application to the verified target, and readback. Body and tags can be accepted together. Prior authorization to select and apply tags avoids a redundant approval round; approval of a body alone does not grant tagging permission. Supplied verbatim text remains unchanged and an authorized save need not wait for optional tags. Timestamp serial suffixes, embedded section headings, leaf associations, full creation paths, failure recovery, and advisory versus applied status are explicit. Retrieval uses tag-only or combined tag/text filters and discloses any wider lexical search. Taxonomy reorganization remains outside a note tagging request.

Reviewed concrete command paths: commands.run_tags_list/run_tags_tree/run_tags_show/run_tags_apply and HTFSAdapter.section_tags/query_resource_paths; TAG-04 explains leaf associations and full hierarchy paths. The existing test_bundled_htfs_resource_tagging_survives_reopening observes a real leaf tag query and readback. Existing tag/search and preservation tests remain the executable evidence; no assertion that tests compel an external agent to obey these instructions. Both skill fingerprints in the existing conformance mapping require review and refresh; runtime-source hashes remain unchanged. The earlier agent-skills ledger remains historical.

Validation: skill YAML validation, conformance runner (including the 136-test suite), specification finite checker and diff whitespace check are rerun below; results are recorded after execution. Example commands were checked against CLI parsing and the adapter. No actual diary was read or changed for this maintenance task.

DEC-H2 execution results: both skill validators passed; the conformance runner reported 79 obligations and 10 probes supported within scope and its full suite passed 136 tests. Selected specification finite models passed. `git diff --check` passed. No new agent-compliance guarantee is inferred.
