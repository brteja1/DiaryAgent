# Diary Agent specification

Version: 1.2. Date: 12 December 2026.

## 1. Authority and terms

This document gives the behavior requirements for Diary Agent. Each requirement has a stable ID. The application must meet these requirements. A test with a pass result gives evidence only for its specified scope.

- **DOC-01**: Use this document as the behavior authority, subject to direct user instructions. Use Requirements as the feature index. Use Design for architecture, AGENTS for contributor instructions, and README for setup and use. Change this specification before an approved behavior change. Then change the related documents.
- **DOC-02**: Keep approved targets, implementation status, and open decisions separate. Future contains proposals only. Historical findings do not add current requirements. Tests do not show full conformance.

This revision uses ASD-STE100 Issue 9 as its language reference. [STE.md](specification/STE.md) gives the technical terms and review limits. Code, paths, key names, and literal examples keep their spelling.

| Technical term | Definition |
| --- | --- |
| Diary directory | The configured root for content and HTFS metadata. |
| Day file | A UTF-8 Markdown file with a `dd_mm_yyyy.md` filename. |
| Section | A timestamp heading and its body, up to the next timestamp heading. |
| Section ID | The filename and timestamp, separated by `#`. Example: `26_03_2026.md#14:30:2`. |
| Resource path | An absolute section file path with `#<timestamp>` at the end. |
| TODO | A Markdown checkbox line with a space, `x`, or `X` as its state. |
| Pending task | An open TODO, its raw metadata, its source file, and its line number. |
| Draft | Text that the user can change before storage. |
| Proposal | The full text that an AI agent shows for user acceptance before storage. |
| Recovery record | Stored operation intent, progress, and previous and intended state. |
| Receipt | A stored record of an operation that is completed or resolved by the user. |

## 2. Scope and approved change

Diary Agent is a Python terminal application for one user. Markdown is the content authority. HTFS stores tag metadata. The application stores notes, lists TODOs, shows day files, manages sections and tags, and searches local history.

D-13 removes built-in model calls and model configuration. AI agent skills give optional aid outside the application. The application must not select a model, start a model service, or download a model. Agent skills must use the existing CLI for storage.

D-01 through D-12 stay approved, except for the changes recorded under D-13. Installation must use an isolated Python environment. Android clients, web clients, synchronization, encryption, and background agents are outside this change.

## 3. Storage and dates

- **DATA-01**: Use the configured diary directory. Make it when necessary. Use UTF-8 and `dd_mm_yyyy.md` day filenames.
- **DATA-02**: Add each accepted nonempty capture under a `## HH:MM` heading. Add blank-line separation outside the submitted body. For repeated captures in one minute, use `## HH:MM:2`, then increasing serial numbers. Keep existing section IDs.
- **DATA-03**: Use `## HH:MM` and `## HH:MM:<serial>` as section boundaries. Other headings are body text. Text before the first timestamp heading is outside the parsed sections.
- **DATA-04**: Accept a correct Gregorian `dd_mm_yyyy` day or a relative day integer. Resolve relative days from the local current date. Reject other formats, impossible dates, and results outside the runtime date range. Do not wrap or clamp dates.
- **DATA-05**: Use the local current day unless the user supplies a day. Use the selected day as the TODO reference date. Use the local current clock time for the capture heading.
- **DATA-06**: Include all immediate `*.md` files in TODO and text-search history. Do not search subdirectories. Use only correctly dated filenames for day navigation, the day picker, and the latest-entry choice. Keep other files unchanged.
- **DATA-07**: Keep filename/timestamp section IDs. Timestamp-shaped headings always start sections. This rule also applies to headings in submitted text. Do not escape or change submitted headings without user action.
- **DATA-08**: Use a section ID only if one and only one section matches it. Let the user see the full file when IDs are duplicated. Do not change content or tags for an ambiguous ID. Report missing and ambiguous IDs independently. Keep unique IDs in that file usable.
- **DATA-09**: Manual file or heading changes make new IDs. Do not transfer tag associations automatically. Metadata migration needs an operation approved by the user. This requirement does not add a migration command.

## 4. Commands and installation

- **CLI-01**: Keep `python diary_agent.py` as the entrypoint. With no command, start interactive capture. Do not accept `--model` or `tags suggest`.

| Command | Inputs | Result |
| --- | --- | --- |
| `capture` | `[--day DAY] [--text TEXT]` | Store a note, or report empty input. |
| `todos` | None | List pending tasks. Let the user select tasks in a terminal. |
| `show` | `[DAY]` | Show the selected day. Default to today. |
| `search` | `[QUERY] [--tags FILTER]` | Show local excerpts. |
| `tags show` | `DAY [TIME]` | Show section tags. |
| `tags apply` | `DAY TIME TAG...` | Make supplied tags as necessary and add associations. |
| `tags ls` / `tags list` | None | List tags. |
| `tags tree` | `[TAG]` | Show the taxonomy or a subtree. |
| `tags delete` | `TAG [--descendants] [--unused-only] [--yes]` | Delete taxonomy tags after checks and confirmation. |
| `recovery list` | `[--all]` | List pending records. Optionally include receipts. |
| `recovery show` / `recovery retry` | `OPERATION_ID` | Show a record or retry its metadata operation. |
| `recovery resolve` | `OPERATION_ID --reason TEXT [--yes]` | Keep a resolution receipt. |

`DAY` uses DATA-04. `TIME` includes the serial suffix if there is one.

- **CLI-02**: Return 0 for success and usual no-result outcomes. Return 1 for application failure, 2 for usage errors, and 130 for handled keyboard interruption. Same diagnostic text is not an interface guarantee.
- **CFG-01**: Read `~/.config/diary_agent/config.txt` as `key=value` lines. Ignore blank lines, comment lines, and lines without `=`. Expand `~` in paths.
- **CFG-02**: The `diary_path` value must not be empty. Use only the pinned `deps/HTFS` backend. Ignore legacy model and backend-path settings. Do not request a model or an external backend path.
- **CFG-03**: If configuration is missing or incomplete, request a diary directory in an interactive terminal. Write the configuration after a valid answer. Without a terminal, report the required configuration and fail.
- **CFG-04**: Store only the diary-path setting in new configuration files. Legacy model settings must have no effect.
- **DEP-01**: Keep HTFS as the pinned `deps/HTFS` Git submodule. Use its Python API through `HTFSAdapter`. Do not search for an executable or a different checkout. Installation must initialize submodules and install the local Python dependency.
- **DEP-02**: Before command dispatch, check the bundled backend and the diary tagging boundary. If the backend or boundary is unavailable, stop before diary-content writes or the primary workflow. Help and usage errors need no boundary initialization. Do not hide later HTFS failures as success.
- **DEP-03**: Give an installer that uses a repository-local virtual environment. Check the supported Python version and submodule availability. Give a useful error if setup fails. Use that environment for documented commands and tests.
- **LLM-01**: Retired by D-13. The five built-in model tasks are removed. Agent aid must follow AGENT-01 through AGENT-03.
- **AGENT-01**: Give skills for note proposals, TODO review, search answers, tag suggestions, and tag-filter aid. Keep these skills outside the runtime. A skill must read the applicable CLI contract before use.
- **AGENT-02**: Show the full generated note proposal before storage. Get user acceptance for the full proposal. A request to generate text is not acceptance. Save supplied final text without changes. Use the diary-capture skill for storage and uncertain outcomes.
- **AGENT-03**: Use retrieved excerpts for search answers. Give source file and section references. Tell the user when the evidence is not sufficient. Suggest existing tags without automatic application. Apply tags or complete tasks only when the user requests that action.

- **AGENT-04**: Give a capture helper for an approved UTF-8 file and an optional diary day. Reject invalid UTF-8 and NUL before capture. Use unattended capture once, without automatic retries, and keep valid input bytes. Verify the body, then report the file and section or a no-change outcome. Distinguish errors before capture from uncertain results after capture starts. The helper gives neither user acceptance nor isolation from concurrent writers.

## 5. Capture

- **CAP-01**: Open one multiline editor. Give text entry, cursor movement, and a status toolbar. `Ctrl+D` submits the draft. Empty or whitespace-only input makes no section.
- **CAP-02**: Do not give a built-in rewrite action or rewrite hint. Use AGENT-01 for aid before capture.
- **CAP-03**: In an agent note proposal, use target-day history as context. Do not restate old notes as new events. Keep facts and necessary nested bullets. Show proposed cleanup as part of the full proposal.
- **CAP-04**: Review generated content outside the editor under AGENT-02. Rejection or generation failure must not change stored content. The user can change an accepted proposal before last submission.
- **CAP-05**: Do not give a built-in tag-suggestion action. Agent suggestions must not make or apply tags.
- **CAP-06**: Store submitted content without changes. Keep relative date words, indentation, metadata, duplicate lines, and trailing spaces. Timestamp headings and outer blank-line separation are storage framing. Do not trim or reformat the body.
- **CAP-07**: After interactive storage with a success result, show the last unique section ID and a preview before the tag prompt. If that ID is ambiguous, omit the prompt and report the problem. Let the user skip tags. Cancellation keeps the stored note. Do not request suggestions automatically.
- **CAP-08**: Without `prompt_toolkit`, read lines from stdin until an empty line or EOF. Use the same storage rules. This input mode has no editor hotkeys.
- **CAP-09**: With `--text`, do not open an editor or a tag prompt. Empty input makes no section.
- **CAP-10**: Store the supplied `--text` body without changes. Unattended capture must not generate a proposal or change the text.
- **CAP-11**: Duplicate comparisons in an agent review are advisory. Show each proposed removal in the full proposal. Do not treat a near-match heuristic as equality.
- **CAP-12**: An empty accepted proposal makes no section. Nonempty submitted text stays eligible for storage, also duplicate text. Show source references for proposed TODO omissions.
- **CAP-13**: Acceptance applies only to the displayed proposal. Include date expansion, metadata, duplicate removal, and cleanup before acceptance. Do not change the accepted last body during storage. Cancellation of the full capture writes nothing.

## 6. TODOs

- **TODO-01**: Find open `- [ ]` lines across history. Recognize completed `- [x]` and `- [X]` lines. Keep indentation and raw due/priority fields when changing checkbox state.
- **TODO-02**: An agent can propose relative-date expansion for open TODOs only. Use the selected diary day as the reference. `today` means that day. `tomorrow` means the next day. A weekday means its nearest occurrence on or after that day. Use `DD-MM-YYYY` for generated dates. Do not change completed tasks or existing literal dates automatically. Get acceptance as specified in CAP-13.
- **TODO-03**: Show pending text, metadata, source file, and one-based line number. Complete only selected tasks after validation. Empty selection changes nothing. Reject the full malformed or out-of-range selection before writes. Repeated valid indices select one task once.
- **TODO-04**: An agent can compare normalized task text without due/priority fields. Compare against open tasks only. Duplicate removal needs full-proposal acceptance. Verbatim storage keeps duplicates.
- **TODO-05**: Show proposed omissions of tasks with similar text with their existing source references. Do not delete tasks without acceptance.
- **TODO-06**: A failed or inconclusive similarity review gives no conclusion about task equality. Keep the initial content.
- **TODO-07**: Open pending-task review only through `todos`. Do not offer it after capture. The viewer can still toggle a selected checkbox.
- **TODO-08**: Use correct Gregorian `DD-MM-YYYY` dates and `low`, `medium`, or `high` for generated metadata. Read valid legacy hyphen, ISO, and underscore due dates without rewriting them. Keep unknown priorities and invalid due values as unvalidated text. Distinguish validated and unvalidated fields in structured observations. Do not reject a verbatim note because metadata is invalid. Report date overflow. Keep filename and day-input syntax unchanged.
- **TODO-09**: Without an interactive stdin terminal, list pending tasks and return success. Do not prompt, consume piped selections, or change task state. Empty history is a usual result. DEP-02 still applies.
- **TODO-10**: Keep affected-file snapshots and selected raw task data from list loading. Before the first write, reread each affected file. Check its snapshot and each selected open task. If a file or task changed or disappeared, reject the full selection without task writes. Refresh the list and select tasks again. Do not substitute a task by line number. This check gives no isolation after validation. Later write failures follow PERSIST-01 through PERSIST-05.

## 7. Viewer and section changes

- **VIEW-01**: Show today by default. If today is missing, offer the latest correctly dated entry. For a missing day requested by the user, report no entry without substitution.
- **VIEW-02**: Show content in a scrollable read-only text area. Tags can appear as display annotations. Without the terminal UI, print content. The user can still select content and tag changes.
- **VIEW-03**: Use `[` and `]` for the immediately earlier and later dated entry. Compare parsed calendar dates. At a boundary, keep the current entry. Use `g` for an in-place day picker with substring filtering, newest first. Include labels and previews. `Esc` cancels. Empty history gives no navigation target.
- **VIEW-04**: `Space` toggles the checkbox at the cursor without changing metadata. A non-TODO line changes nothing. `e` edits the current timestamp section. A nonempty submission replaces its body and keeps its heading. An empty submission makes no replacement.
- **VIEW-05**: `t` manages current-section tags. `d` asks for confirmation before section and metadata deletion. Rejection changes nothing.
- **VIEW-06**: Refresh after correct changes. Give `q`, `Esc`, and `Ctrl+C` to exit. Do not add model reorganization.
- **VIEW-07**: Suspend viewer rendering for subsidiary prompts and editors. Use thread mode for synchronous prompts from an active asyncio context. Do not start a conflicting application on that event loop.
- **VIEW-08**: An edit replaces only the selected body. Deletion removes only the selected section and its owned framing. Keep each byte outside that span unchanged. This includes preambles, spaces, line endings, and terminal newlines. Do not reconstruct the full file.
- **VIEW-09**: Find one target and its start and end positions before a write. For missing, ambiguous, or unsafe targets, report the problem without writes. This guard gives no atomicity or concurrent-edit guarantee.

## 8. Tags and recovery

- **TAG-01**: Use the diary directory as the HTFS boundary. HTFS owns `.tagfs.db` and `.tagfs.ttl`. Initialize metadata at startup when necessary. For a new boundary, make `People`, `Place`, `Topic`, `Project`, and `Area` without another prompt. Do not associate these tags with sections. Keep the taxonomy on later startups. Do not restore deleted starter tags.
- **TAG-02**: Tag sections only. Map section IDs through the adapter. Accept resource paths only for immediate Markdown files in the configured diary boundary. Do not map a foreign path by filename alone.
- **TAG-03**: Show top-level tags and full names and hierarchical paths, also after commas. Get user confirmation before interactive prompts make tags. A user request for `tags apply` approves its supplied tag creation and associations.
- **TAG-04**: Pass hierarchical paths unchanged to HTFS. Use the leaf name for resource associations. Do not keep a different hierarchy.
- **TAG-05**: `tags apply` adds associations. Viewer tag management replaces associations. Agent suggestions stay advisory.
- **TAG-06**: Keep taxonomy deletion separate from section untagging. With `--descendants`, delete children before parents. With `--unused-only`, refuse if any target tag is used. Get confirmation or `--yes`. Refuse unattended deletion without `--yes`. Do not delete diary text through these flags.
- **TAG-07**: Return different `Cancelled` and `Accepted(tags)` results. Cancellation leaves previous tags unchanged and starts no mutation. Accepted empty selection clears associations. Accepted nonempty selection replaces them. Keep taxonomy tags and content. Use the persistence coordinator for accepted changes.
- **PERSIST-01**: For content and metadata changes, store recovery intent first. Write Markdown next. Then set intended metadata. Do not delete resources before confirmed content deletion. Tag-only operations keep Markdown unchanged.
- **PERSIST-02**: Before either store changes, record operation ID, targets, type, previous and intended content fingerprints, previous and intended tags, and progress. Keep deletion targets after content deletion. If intent storage fails, do not start mutation. Post-capture tagging is a separate operation.
- **PERSIST-03**: Distinguish success, failure without confirmed change, partial completion, and uncertain outcome. After confirmed content storage and metadata failure, keep the content. Report pending metadata and the operation ID. Do not claim rollback, atomicity, or a confirmed save for uncertain content.
- **PERSIST-04**: Before retry, compare current state with the record. Retry metadata only. Do not replay capture, edit, or content deletion. Stop on divergent or ambiguous content. Set intended associations without duplicate resources. Keep completion receipts. Repeating a completed operation must cause no mutation, even after later manual changes.
- **PERSIST-05**: Keep pending records and previous tags until verified backend close/readback or user resolution. Do not hide resource-deletion errors. Give recovery commands. Startup still requires HTFS. These rules give no power-loss durability, multi-store atomicity, automatic rollback, or unlimited concurrency safety.

## 9. Search and quality

- **SEARCH-01**: The query or tag filter must not be blank. Score local lexical overlap in section bodies and available tags. Use text chunks for files without sections. Return the highest scores, with a default limit of six. The current tokenizer uses ASCII letters and digits.
- **SEARCH-02**: Restrict tag-filter results to matching sections. Use HTFS expressions with `&`, `|`, `~`, and parentheses. Without a query, list matching sections and tags.
- **SEARCH-03**: Pass tag expressions to HTFS. Do not translate natural language in the CLI. Invalid expressions must not cause an unfiltered search.
- **SEARCH-04**: Retired for the runtime by D-13. Agent answers follow AGENT-03.
- **SEARCH-05**: Print local results with source references. A backend failure is an error. It must not become unfiltered retrieval with a success result.
- **SEARCH-06**: No matches is a usual result. Search must not change content or apply tags.
- **QUAL-01**: Keep Markdown local and readable. Do not add a cloud dependency or automatic model download.
- **QUAL-02**: Keep terminal prompts safe for the active event loop. Show hints only for available actions.
- **QUAL-03**: Report configuration, dependency, backend, and command failures clearly. Keep documented input/display fallbacks. Do not hide errors as correct no-change outcomes.
- **QUAL-04**: Keep day filenames, headings, section IDs, metadata syntax, and the Python entrypoint compatible. D-13 removes model CLI features with user approval. Do not add an incidental storage migration.

The module boundaries stay in [Design.md](Design.md). All operational mutations use the persistence coordinator. HTFS setup stays a separate preflight operation.

## 10. Decisions and implementation evidence

| Decision | Approved behavior | Evidence location |
| --- | --- | --- |
| D-01 | Storage of the unchanged submitted body. Acceptance before generated changes. | CAP-04/06/10–13. contracts tests. |
| D-02 | Pending-task review only through `todos`. | TODO-07. command tests. |
| D-03 | Historical five-task model inventory. D-13 replaces it. | LLM-01. AGENT-01–03. |
| D-04 | Calendar ordering and correct day filenames. | DATA-06. VIEW-03. |
| D-05 | Filename/timestamp IDs and ambiguity guards. | DATA-07–09. |
| D-06 | Byte preservation outside selected spans. | VIEW-08/09. |
| D-07 | Mandatory pinned HTFS. | DEP-01/02. HTFS.md. |
| D-08 | Recorded intent, truthful outcomes, metadata-only retry. | PERSIST-01–05. recovery tests. |
| D-09 | Cancellation differs from accepted empty tags. | TAG-07. contracts tests. |
| D-10 | One behavior authority. | DOC-01/02. |
| D-11 | Generated TODO metadata rules. Legacy preservation. | TODO-02/08. |
| D-12 | Unattended listing and stale-selection rejection. | TODO-03/09/10. |
| D-13 | Remove built-in model integration. Give agent skills and isolated installation. | AGENT-01–03. DEP-03. task review. |

D-01 through D-12 have application coverage in the recorded sequential scope. D-13 has the checks recorded in the task review. Use [ConformanceReview.md](conformance/ConformanceReview.md) for executed checks and unchecked scope. Do not infer full conformance from this table.

## 11. Verification

Connect tests to requirement IDs and observable outcomes. Examine results and data that must stay unchanged. Use temporary diary and configuration roots. Keep terminal integration, backend integration, finite models, and proof claims separate.

```bash
.venv/bin/python -m compileall -q diary_agent.py diary_agent_app
.venv/bin/python -m pytest -q tests/test_diary_agent.py tests/test_contracts.py tests/test_recovery.py
.venv/bin/python scripts/conformance/check_implementation.py --render-docs
.venv/bin/python scripts/specification/check_consistency.py --output docs/specification/evidence.json
```

[MathematicalModel.md](specification/MathematicalModel.md) gives finite model carriers and bounds. [ConsistencyReview.md](specification/ConsistencyReview.md) separates historical conflicts from current checks. Finite checks do not prove global consistency, arbitrary text behavior, termination, durability, or concurrent execution.
