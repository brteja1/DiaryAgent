# Design

[Specification.md](Specification.md) defines behavior. This document describes the current boundaries.

The stable `diary_agent.py` entrypoint calls `diary_agent_app.cli`. Parsing and startup preflight occur before command dispatch. Configuration stores the diary directory. HTFS loads only from the pinned `deps/HTFS` submodule.

| Module | Responsibility |
| --- | --- |
| `cli.py` | Parser, configuration, preflight, dispatch, exit handling |
| `commands.py` | Capture, TODO, viewer, search, tag and recovery workflows |
| `service.py` | Domain operations, history, identity and selection guards |
| `core.py` | Configuration, dates, TODO parsing and lexical retrieval helpers |
| `models.py` | Shared records |
| `todo_metadata.py` | Raw metadata interpretation without rewriting |
| `markdown.py` | Exact section spans and byte-preserving changes |
| `persistence.py` | Intent journal, content-first operations, metadata retry and receipts |
| `htfs_adapter.py` | Sole HTFS API boundary and resource-path validation |
| `ui.py` | Plain editor, tag dialogs and TODO selection |
| `viewer.py` | Day viewer and picker |

Capture accepts the final body and stores it without proposal processing. Interactive capture then identifies the last parsed unique section before offering tags. Embedded timestamp headings remain section boundaries. An ambiguous target skips tagging with a diagnostic. Text capture skips all editor and tag prompts.

External skills prepare proposals and obtain acceptance before calling the unattended CLI. They do not import internal storage APIs, modify journals or start runtime model services. Search answers cite CLI excerpts; tags and task completion require explicit user requests.

Operational mutations use the persistence coordinator. It records intent before mutation, writes content first, then reconciles metadata. Retry verifies recorded state and changes metadata only. Receipts remain after completion or resolution. Backend setup remains separate startup work.

Section changes use unique timestamp IDs and exact source spans. Resource paths must resolve to immediate Markdown files within the diary boundary. TODO selections retain snapshots and raw task identity and reject affected-file drift before writes. These checks do not provide isolation after validation.

The installer uses an isolated `.venv`. Dependency installation and verification do not initialize a user diary. Tests use temporary roots and controlled failure boundaries. See [HTFS.md](HTFS.md), [Testing.md](Testing.md), and [conformance/ConformanceReview.md](conformance/ConformanceReview.md).

The external `scripts/capture_note.py` helper reads an approved UTF-8 file, resolves the day through core, and invokes the stable CLI once. It checks the exact appended body against before/after file bytes and returns JSON. It uses no storage internals and does not retry content writes. This check does not isolate concurrent writers.
