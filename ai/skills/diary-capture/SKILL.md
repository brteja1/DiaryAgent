---
name: diary-capture
description: Save user notes or approved conversation summaries to a local Diary Agent diary, including backdated entries and explicit TODOs, through its unattended CLI.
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

## Use the supported capture path

Read the checkout's [configuration and setup](../../../README.md#configuration)
when needed. The app requires `diary_path` in
`~/.config/diary_agent/config.txt` and the pinned `deps/HTFS` backend even without
an LLM. If setup/configuration is missing, report the specific blocker and obtain
any missing diary location before configuring it. Do not guess another diary or
edit configuration merely to disable a model. A configured Ollama model is not
called by the unattended text path.

Run `diary_agent.py capture --text=BODY` with stdin disconnected from a terminal.
Do not pipe the body into bare `capture`: that selects an editor/fallback path.
Use an argument array with `shell=False` so quotes, `$()`, backticks, Unicode and
multiline Markdown stay literal. `--text=` also handles bodies beginning with
hyphens. Never interpolate note text into shell commands.

For a multiline body, write the exact accepted text to a temporary UTF-8 file
using a file-writing tool. Then run this pattern with the checkout's Python
interpreter, adjusting paths and the optional day argument:

```python
from pathlib import Path
import subprocess
import sys

repo = Path("/absolute/path/to/DiaryAgent")
body = Path("/absolute/path/to/accepted-note.md").read_bytes().decode("utf-8")
args = [sys.executable, str(repo / "diary_agent.py"), "capture",
        "--text=" + body]
# For a backfill only:
# args.append("--day=25_03_2026")
result = subprocess.run(args, cwd=repo, stdin=subprocess.DEVNULL,
                        capture_output=True, text=True, shell=False)
print(result.stdout, end="")
print(result.stderr, end="", file=sys.stderr)
raise SystemExit(result.returncode)
```

Do not append Markdown directly, call storage internals, or write HTFS databases.
The CLI performs backend preflight, timestamp allocation and journaled
persistence. It adds storage framing and preserves the submitted body. Unattended
capture skips proposal prompts and post-save tagging. Remove temporary note
files you created once they are no longer needed.

## Check and report the result

- Inspect the exit status and diagnostics. Status 0 also covers empty/no-change
  outcomes; confirm that a capture was reported before claiming a save. Output
  is human-readable, not a stable machine protocol. Report the actual day/file
  and any pending recovery ID. Do not infer a section time from the wall clock.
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

For contract details, consult [Specification.md](../../../docs/Specification.md):
CAP-06/09–13, DATA-02–08, TODO-02/08, DEP-01–02 and PERSIST-01–05.
