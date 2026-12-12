# AGENTS

## Purpose and authority

Operational guidance for coding agents in this repository. Diary Agent is a local-first Python CLI for Markdown capture, persistent TODOs, day viewing/tagging and local text search.

Subject to direct user instructions, [docs/Specification.md](docs/Specification.md) is the authoritative behavior contract (D-10). Read its applicable IDs and decision/implementation status before editing. [docs/Requirements.md](docs/Requirements.md) is a feature index; [docs/Design.md](docs/Design.md) describes architecture; [README.md](README.md) covers setup/use. They do not define competing requirements. [docs/Future.md](docs/Future.md) contains nonbinding proposals.

## Current work status

D-01 through D-13 are decided in specification v1.1. D-13 removes runtime model integration and uses external agent skills. D-07's mandatory bundled HTFS integration is implemented and tested. Save/consent, calendar navigation, identity guards, byte preservation, tag-selection outcomes and TODO selection guards now have acceptance coverage. D-08 recovery and D-11 metadata validation/preservation now have implementation and fault-injection coverage. See `docs/conformance/ConformanceReview.md` for repaired findings and the remaining unchecked integration scope. Passing regressions do not establish full conformance.

Follow the decided contract when fixing an affected workflow, rather than treating a known contradiction as a requirement. Keep changes reviewable and identify the pending target they address.

## Module boundaries

- `diary_agent.py`: stable entrypoint. `cli.py` owns parsing/startup, `commands.py` workflows, `service.py` domain/storage, and `markdown.py` exact section spans.
- `diary_agent_app/core.py`: config/parsing I/O, date/TODO helpers, retrieval and shortlisting.
- `diary_agent_app/models.py`: shared records. `todo_metadata.py` interprets raw fields without rewriting them.
- `diary_agent_app/persistence.py`: operation intent, truthful outcomes, content-first changes, metadata-only retry and completion/resolution receipts. All operational mutations use this coordinator; HTFS setup/preflight remains separate.
- `diary_agent_app/htfs_adapter.py`: the only HTFS integration boundary.
- `diary_agent_app/ui.py`: editor, proposal review, dialogs and completion. `viewer.py` owns the viewer/picker.
- `tests/test_diary_agent.py`: regressions and backend integration; `tests/test_contracts.py` holds requirement-based acceptance properties.

## Editing workflow

- Prefer the smallest change satisfying the applicable clauses. Avoid abstractions unless they reduce real complexity.
- Preserve module boundaries, readable Markdown and the stable CLI entrypoint. Identity/storage migrations require an explicit contract change.
- Keep strict date validation under DATA-04; do not accept unrelated formats silently.
- Read CAP-04/06/10–13 before capture changes: keep proposal review separate from final verbatim persistence.
- Read DATA-07–09 and VIEW-08–09 before section changes: unique targets and unrelated-byte preservation are decided obligations.
- Read PERSIST-01–05 and TAG-07 before tag replacement/deletion/cancellation changes. Never conflate cancelled and accepted-empty.
- Follow TODO-02/08 for D-11: generated TODO dates use `DD-MM-YYYY`, while existing values and verbatim text are preserved. This does not change diary filename/day-input syntax. Date expansion requires an accepted agent proposal for an open task; generated priorities are low/medium/high and invalid legacy metadata stays unvalidated.
- Follow TODO-03/09/10 for D-12: unattended `todos` only lists; invalid/out-of-range input changes no tasks; verify affected-file snapshots and selected raw tasks before writing, rejecting stale selections for refresh/reselection.
- Do not reintroduce removed features: an automatic progress screen between two editors or model reorganization in the viewer. Follow the capture/viewer contracts.
- Preserve explicit user control. Roadmap ideas do not authorize automatic tagging, new runtime model tasks, background content edits or unrelated features.
- Delete dead code/superseded tests after replacement behavior is covered. Historical tests can encode implementation gaps; update them to approved behavior rather than weakening the contract.

## Mandatory HTFS

The pinned `deps/HTFS` submodule supplies the backend:

```bash
git submodule update --init --recursive
```

Use its Python API through the adapter, following DEP-01–02 and [docs/HTFS.md](docs/HTFS.md). Do not discover a `tagfs` executable or restore external checkout/config/environment overrides. Keep diary metadata separate from dependency source. Do not edit upstream files or advance the pin incidentally; explicit updates require integration verification.

## UI and agent guidance

- Keep prompt_toolkit event-loop-safe. Suspend display for subsidiary prompts and use thread mode when synchronous prompts run from an active asyncio context.
- Keep editor and viewer hints accurate and nonduplicated. Runtime model actions are removed.
- Use [diary-assist](ai/skills/diary-assist/SKILL.md) for optional external assistance under AGENT-01–03.
- Use target-day history as context, not material to restate. CAP-03 governs heading cleanup/nested bullets; D-01 requires consent to the complete resulting proposal.

## Capturing notes from AI agents

For user requests to save notes or conversation summaries to the diary, read
[diary-capture](ai/skills/diary-capture/SKILL.md). It uses the existing unattended
CLI, preserves supplied text, requires review of generated summaries, and
checks uncertain outcomes before retrying. Keep this user workflow distinct
from the development skills below.

## Skills for future evolution

The following skills live in the external mathematical-abstractions checkout. Read the linked `SKILL.md` before applying a skill; use the relevant steps for the change, keeping the specification authoritative and unresolved decisions explicit.

1. [Specification consistency](/linuxdev/github/mathematical-abstractions/ai/skills/specification-consistency/SKILL.md): use when adding or changing requirements to check their mathematical interpretation, assumptions and consistency. Maintain the existing model and review under `docs/specification/`.
2. [Abstraction discovery](/linuxdev/github/mathematical-abstractions/ai/skills/abstraction-discovery/SKILL.md): use when refactoring workflows or removing duplication to identify readable abstractions grounded in actual behavior. Preserve the approved contract and module boundaries.
3. [Implementation mapping](/linuxdev/github/mathematical-abstractions/ai/skills/implementation-mapping/SKILL.md): use before implementing approved behavior changes to connect specification IDs and selected mathematical abstractions to concrete representations, operations and obligations. Update `docs/conformance/mapping.json` rather than creating a competing mapping.
4. [Implementation conformance](/linuxdev/github/mathematical-abstractions/ai/skills/implementation-conformance/SKILL.md): use after implementation changes or during reviews to check the mapping and runtime behavior against the specification. Record reproducible findings, evidence limits and unchecked obligations in `docs/conformance/`.
5. [Mathematical tests](/linuxdev/github/mathematical-abstractions/ai/skills/mathematical-tests/SKILL.md): use to derive and curate behavior tests from applicable specification obligations and mathematical properties. Trace tests to requirement IDs, retain independent observations of outcomes and preserved data, and remove superseded tests that encode implementation details or contradict the contract.

These skills guide development and verification; they are not runtime dependencies. Passing tests or consistency checks establish only their documented scope, not full implementation conformance. Follow the verification commands below and review semantic changes before regenerating fingerprints.

## Verification and documentation

Update focused behavior tests when behavior changes; see [docs/Testing.md](docs/Testing.md) for coverage and selected mathematical properties. Use focused assertions for outcomes and preserved data in capture, navigation, TODOs, storage and backend failures. Run at least:

```bash
.venv/bin/python -m compileall -q diary_agent.py diary_agent_app
.venv/bin/python -m pytest -q tests/test_diary_agent.py tests/test_contracts.py tests/test_recovery.py
```

After re-reviewing changed runtime/catalog representations, update `docs/conformance/mapping.json` and run `.venv/bin/python scripts/conformance/check_implementation.py --render-docs`. Never refresh semantic fingerprints without reviewing their mapped obligations.

For changed contracts/encodings, update model/review and regenerate evidence:

```bash
.venv/bin/python scripts/specification/check_consistency.py --output docs/specification/evidence.json
```

For an authorized behavior change, update the specification first, then its requirements index and README. Update Design when boundaries/flows change. Keep approved target, current implementation and evidence separate. Reference IDs instead of duplicating long normative passages. Record unresolved product choices rather than inventing assumptions to make a check pass.

Task reasoning and retained guarantees: [PROJECT_MEMORY.md](mathematical-abstractions-formal-reasoning/PROJECT_MEMORY.md).
