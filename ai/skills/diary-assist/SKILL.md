---
name: diary-assist
description: Prepare Diary Agent note proposals, review pending tasks, answer questions from diary excerpts, and suggest tags or HTFS filters through its local CLI.
---

# Diary assistance

Use the existing DiaryAgent checkout and its `.venv/bin/python`. Read the relevant IDs in [Specification.md](../../../docs/Specification.md) before the selected workflow. This skill runs in the calling agent; the application has no model integration. Read-only retrieval does not authorize diary changes.

## Notes and TODO review

Read CAP-03/04/11–13 and TODO-02/04–06/08. For a requested note rewrite or conversation summary, show the complete proposed body and obtain acceptance before storage. Use target-day history as context without restating it as new events. Preserve facts and useful nested bullets. Keep user-supplied final text unchanged.

For relative dates in proposed open TODOs, use the selected diary day, not the wall-clock day. A weekday means the nearest occurrence on or after that day. Generate `DD-MM-YYYY` dates and low/medium/high priorities only when supported by the request. Report overflow or ambiguity. Do not rewrite explicit dates, completed tasks, or legacy metadata automatically.

Retrieve pending tasks with unattended `todos`, using stdin disconnected from a terminal. Normalize task text only for comparison, not storage. Compare open tasks only. Present proposed omissions alongside their existing file and line references. A near match is advisory; an inconclusive comparison does not establish equality. Include every proposed date, metadata, omission and cleanup in the body shown for acceptance.

Use [diary-capture](../diary-capture/SKILL.md) and its supported `scripts/capture_note.py --file` helper to store supplied final text or an accepted proposal. Do not create a new capture wrapper for each save. A request to generate a proposal does not accept unseen output. Reuse acceptance for that exact body; changes need renewed review. Do not complete tasks as a side effect of capturing a note.

Include tag selection in note preparation. Inspect `tags ls` and `tags tree`, then propose a small set of existing tags that describe the note's project, topic or other useful retrieval context. Show the proposed tags separately from the full body. Label new tags and paths explicitly. Obtain acceptance for both body and tags in the same review when possible; body-only acceptance covers only storage. Follow diary-capture's selection, authorization, application and readback steps. Do not leave approved tagging as an unperformed suggestion.

## Answers from diary history

Read SEARCH-01–06 and AGENT-03. Run `search QUERY` with stdin disconnected from a terminal. Use argument arrays and `shell=False`. Cite the returned file and section IDs next to claims. Distinguish a direct excerpt from an inference. If results do not support an answer, say what is missing. Lexical search uses ASCII tokens; no matches does not establish that an event never occurred. Do not invent diary history.

If a tag filter is useful, obtain existing names from `tags ls` or `tags tree`. Translate the requested relation into an HTFS expression: `&` means intersection, `|` means union, and `~` means complement. Use parentheses for grouping. Check the expression through `search --tags EXPRESSION`, optionally with QUERY. Never replace a failed filter with an unfiltered answer without making that change explicit.

For questions about a known project, topic, person or place, inspect the taxonomy and try the matching tag filter instead of relying only on words in the note. Use `tags show DAY TIME` to inspect the tags on a cited result when useful. Keep tag names distinct from hierarchy paths: associations use leaf names; use names returned by the taxonomy and validate the filter through search. For example, if `DiaryAgent` and `Development` exist:

```bash
.venv/bin/python diary_agent.py search --tags 'DiaryAgent & Development'
.venv/bin/python diary_agent.py search --tags 'DiaryAgent' 'installation'
```

The first command retrieves tagged sections without requiring a lexical match. The second combines a tag filter with text scoring. A missing tag or empty tag result does not show that the event never happened: notes can be untagged. When broader retrieval is useful, state that you are widening the search and run an unfiltered lexical query too. Report the scope used for the answer. Search does not authorize retroactive tagging.

## Tags and explicit mutations

Read TAG-02–07 and PERSIST-01–05. Retrieve the taxonomy before suggesting tags. Prefer existing tags and distinguish a proposed new tag. Suggestions do not create or apply tags. Show the exact section target and obtain an explicit request before application; prior authorization for that target remains valid. Use `tags apply DAY TIME TAG...` through the CLI. Do not write HTFS metadata directly. Taxonomy deletion is a separate action with its own confirmation rules.

For an authorized save-and-tag request, the target is the newly saved note: resolve its actual section ID from the capture helper rather than asking the user to approve its generated timestamp. Inspect existing associations, apply the authorized additions and read them back with `tags show`. A request to choose suitable tags authorizes that selection for the stated note; otherwise suggestions need acceptance. Do not infer permission to reorganize the taxonomy, retag other notes or remove existing associations. If the target spans multiple sections, identify the requested scope explicitly.

For requested task completion, use the interactive `todos` selection and the application's stale-selection guards. The unattended command only lists. If the agent cannot operate that interface, give the user the exact task references and command; do not edit Markdown or bypass validation.

For failed or uncertain mutations, inspect the file and existing recovery record before retry. Follow diary-capture's recovery guidance. Do not replay content writes or resolve uncertain receipts without user authorization.
