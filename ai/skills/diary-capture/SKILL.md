---
name: diary-capture
description: Save user notes or approved conversation summaries to a local Diary Agent diary, propose relevant existing tags, and apply authorized tags to verified sections through its unattended CLI.
---

# Capture notes to Diary Agent

Use this skill when the user asks to put notes in their diary. This skill ships
with DiaryAgent; it may be read directly by any agent that can run local Python
commands. Locate the DiaryAgent checkout (three directories above this skill in
the source tree) and use its configured Python environment. If loaded from an
installed copy, locate the checkout from session context or ask for its path.

## Choose the body and day

- A request to save supplied text authorizes capturing that text. Preserve its
  wording, indentation, whitespace and metadata. Do not add session transcripts,
  facts, commitments, due dates or priorities the user did not supply.
- If asked to summarize a conversation or rewrite notes, prepare the complete
  proposed body, show it to the user and obtain acceptance before saving it.
  Reuse acceptance already given for that exact body; further edits require
  review. An instruction to generate a summary is not acceptance of unseen text.
- Use Markdown checkboxes for explicit tasks when preparing an approved draft.
  New proposed TODO metadata uses `[due: DD-MM-YYYY]` and
  `[priority: low|medium|high]`. Keep supplied legacy metadata and relative words
  unchanged in verbatim capture. Do not complete existing TODOs as part of capture.
- Default to the local current day. For backfills use `--day DD_MM_YYYY` or a
  relative integer such as `--day=-1`. Resolve ambiguous dates with the user;
  diary day syntax differs from TODO due-date syntax.
- Let the app generate timestamp headings. Timestamp-shaped lines such as
  `## 14:30` inside supplied text are section delimiters too; do not silently
  escape or rewrite them. Explain this if it affects the requested organization.
- Whitespace-only input creates no section; do not report it as saved.

## Choose useful tags

Read AGENT-03 and TAG-01–05. Before a save, inspect the existing taxonomy:

```bash
.venv/bin/python diary_agent.py tags ls
.venv/bin/python diary_agent.py tags tree
```

Choose a small set of tags that will help retrieve this note later. Prefer the
existing project and topic tags that the note supports. Add a person, place or
area only when relevant. The starter categories `People`, `Place`, `Topic`,
`Project` and `Area` are a taxonomy scaffold, not tags to attach to every note.
Do not infer people, locations or projects absent from the supplied content.

For a generated summary, show proposed tags alongside the complete body, outside
the body itself. Mark each proposed new tag or hierarchy path as new and explain
why existing tags do not suffice. Ask for acceptance of the body and tag list
together, making clear that acceptance authorizes both. Acceptance previously
given for a body alone does not authorize a later tag proposal.

If the user supplied tags, or explicitly asked you to select and apply suitable
tags, use that authorization without another approval round. Otherwise keep
suggestions advisory. Do not delay an already authorized save for optional tag
approval: save the note and report any unapplied suggestions. A save request
alone does not authorize tag creation or application. Do not insert tag text
into the approved body as a substitute for HTFS associations.

## Use the supported capture path

Read the checkout's [configuration and setup](../../../README.md#configuration)
when needed. The app requires `diary_path` in
`~/.config/diary_agent/config.txt` and the pinned `deps/HTFS` backend. If setup/configuration is missing, report the specific blocker and obtain
any missing diary location before configuring it. Do not guess another diary.

Write the exact approved text to a UTF-8 file using a file-writing tool. Do not trim
whitespace or change line endings. Then use the supported helper from the checkout:

```bash
.venv/bin/python scripts/capture_note.py --file /absolute/path/to/accepted-note.md
# Optional backfill:
.venv/bin/python scripts/capture_note.py --file /absolute/path/to/accepted-note.md --day=25_03_2026
```

Do not create a Python wrapper or verification script for each save. This helper
reads the configured diary, pins the selected day, calls the unattended CLI once
with an argument array and disconnected stdin, and checks the resulting file.
It does not grant acceptance. It does not retry capture. Do not interpolate note
text into shell commands. Use an ordinary file path; `--file` does not read stdin.
Run the helper with the checkout's `.venv/bin/python` and checkout as the working
directory. Use absolute paths when the calling tool has a different directory.

Do not append Markdown directly, call storage internals, or write HTFS databases.
The CLI performs backend preflight, timestamp allocation and journaled
persistence. It adds storage framing and preserves the submitted body. Text capture skips editor and post-save tagging prompts. Remove temporary note
files you created once they are no longer needed.

## Check and report the result

- Read the helper's JSON result and exit status. `saved` with `verified: true`
  gives the observed `file` and `section_id`. Report those references.
  `no_change` means no note was saved. `not_started` reports an input, setup or
  process-start error. `uncertain` means storage needs inspection before retry.
  A missing result after interruption also requires inspection. Successful CLI
  exit alone is not verification. The check does not isolate concurrent writers.
- A timeout, interruption or nonzero status may follow a content write. Inspect
  the target file and `recovery list` / `recovery show OPERATION_ID` before
  deciding whether the note exists. Do not rerun capture blindly: repeated
  captures intentionally append duplicates, and capture is not idempotent.
- If metadata reconciliation is pending, use the existing operation's
  `recovery retry OPERATION_ID` when appropriate to the authorized save. It
  retries metadata only. Stop and report divergent/uncertain content rather
  than replaying an append or resolving a receipt on the user's behalf.
- Apply tags only if the user requested them. Identify the exact unique saved
  section from the file/journal before `tags apply DAY TIME TAG...`; do not guess
  the latest section when another writer could have appended. Suggestions alone
  do not authorize application. A tagging failure does not undo a saved note.

## Apply and verify authorized tags

After `saved` with `verified: true`, use the helper's exact `section_id`. For
`12_12_2026.md#06:36:2`, use day `12_12_2026` and time `06:36:2`; keep the serial
suffix. Check that the target is still unique and its body is the intended note.
If the body contains timestamp headings, it spans parsed sections: identify the
intended targets before applying tags rather than treating the whole append as
one section. Do not tag a missing, ambiguous or uncertain capture.

The following is an example only; use the observed target and authorized tags:

```bash
.venv/bin/python diary_agent.py tags show 12_12_2026 06:36:2
.venv/bin/python diary_agent.py tags apply 12_12_2026 06:36:2 Project/DiaryAgent Topic/Development
.venv/bin/python diary_agent.py tags show 12_12_2026 06:36:2
```

`tags apply` adds associations and can create supplied tags and hierarchy links.
Pass full approved paths unchanged. HTFS associates their leaf names, so readback
can show `DiaryAgent` and `Development`. Confirm each intended leaf is present;
existing unrelated tags must remain. Use `tags tree` to check a newly approved
hierarchy. Do not use taxonomy deletion to remove an association or silently
replace the section's tag set.

Report the saved section and the tags confirmed by readback. Distinguish applied,
proposed and failed tags. If tagging fails, keep the saved note and inspect the
tag operation's recovery record; retry its metadata only when appropriate.
Do not capture the note again to fix tagging.

For contract details, consult [Specification.md](../../../docs/Specification.md):
CAP-06/09–13, DATA-02–08, TODO-02/08, AGENT-02–04, TAG-01–07,
DEP-01–02 and PERSIST-01–05.
