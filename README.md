# Diary Agent

A local Python CLI for Markdown notes, persistent TODOs, day navigation, section tags, and local search. Optional AI help runs through agent skills. The application needs no model service or model packages.

## Install

Use Python 3.10 or later, Git, and Python venv/pip support. Clone this repository, then run:

```bash
python3 scripts/install.py
.venv/bin/python diary_agent.py --help
```

The installer initializes the pinned HTFS submodule, creates `.venv`, installs dependencies there, and checks imports and package compatibility. It does not modify your diary. If your operating system supplies venv separately, install that package first. Dependency installation needs access to Git and your Python package index. Existing submodule content stays at the recorded revision.

To check an existing installation:

```bash
python3 scripts/install.py --check
```

## Configuration

Start `.venv/bin/python diary_agent.py` in a terminal. If necessary, it asks for your diary directory. For unattended use, create `~/.config/diary_agent/config.txt` first:

```ini
diary_path=/absolute/path/to/diary
```

Legacy model and external-backend settings have no effect. The bundled HTFS API is mandatory. Metadata and recovery records live with the diary, separately from dependency source. See [HTFS.md](docs/HTFS.md).

## Use

```bash
.venv/bin/python diary_agent.py                         # interactive capture
.venv/bin/python diary_agent.py capture --day=-1
.venv/bin/python diary_agent.py capture --text='A note'  # exact text, no prompts
.venv/bin/python diary_agent.py todos
.venv/bin/python diary_agent.py show 26_03_2026
.venv/bin/python diary_agent.py search 'project'
.venv/bin/python diary_agent.py search --tags 'Project & ~Archived'
.venv/bin/python diary_agent.py tags ls
.venv/bin/python diary_agent.py tags tree
.venv/bin/python diary_agent.py tags apply 26_03_2026 14:30 Topic/Work
.venv/bin/python diary_agent.py recovery list
```

In capture, `Ctrl+D` submits the final body. Interactive capture offers explicit tagging after storage and shows its section target. Text capture skips that prompt. The application preserves submitted text, including duplicates and TODO metadata. Generated proposals need acceptance in the agent conversation before storage.

Days use `DD_MM_YYYY` or a relative integer. Generated TODO dates use `[due: DD-MM-YYYY]`; priorities use `[priority: low|medium|high]`. Existing legacy metadata stays unchanged. Unattended `todos` only lists tasks; interactive selections reject stale files before writes.

In the viewer, use `[` and `]` for calendar navigation, `g` for the day picker, `Space` to toggle a TODO, `e` to edit a section, `t` for tags, and `d` to delete with confirmation. Exit with `q`, `Esc`, or `Ctrl+C`. Duplicate section IDs block targeted changes.

Search returns local excerpts and source references. Text tokens currently use ASCII letters and digits. Tag filters use HTFS expressions with `&`, `|`, `~`, and parentheses.

If content storage succeeds but metadata fails, keep the operation ID. Inspect `recovery show ID` and use `recovery retry ID` for metadata only. Do not repeat capture blindly: capture intentionally appends duplicates. Recovery does not provide atomic multi-store writes or concurrent-writer isolation.

## Agent skills

Read [diary-assist](ai/skills/diary-assist/SKILL.md) for note proposals, TODO review, answers from diary excerpts, tag suggestions, and tag-filter assistance. Read [diary-capture](ai/skills/diary-capture/SKILL.md) to save supplied text or an accepted proposal. Any local agent can read these skills and use the existing CLI. No agent framework runs inside Diary Agent.

To register both skills with Claude Code or Codex, run from this checkout:

```bash
python3 scripts/install_skills.py --agent claude
python3 scripts/install_skills.py --agent codex
# Or register with both:
python3 scripts/install_skills.py --agent both
```

The script creates directory symlinks in `~/.claude/skills` for Claude Code and `~/.agents/skills` for Codex. Add `--dry-run` to preview. For a custom skill directory, use `--agent codex --skills-dir ~/.codex/skills` (or `--agent claude --skills-dir PATH`). Correct existing links stay in place. Conflicting files, directories, and links cause an error before link creation. Filesystem errors can leave some new links; rerun after resolving the error. Links follow checkout updates, so keep the checkout in place. Resolve a skill directory symlink to find the source checkout. Restart the agent if the skills do not appear. To unregister a skill, remove its destination symlink only.

The default locations follow the [Claude Code skill documentation](https://code.claude.com/docs/en/skills) and [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills).

The skills inspect the existing taxonomy, propose relevant tags alongside notes, apply authorized additions to the verified saved section, and check them with `tags show`. They also use tag filters for retrieval. A save request alone does not authorize tagging; accepted tags or a request to select and apply tags does.

For approved notes in a UTF-8 file, use the supported helper:

```bash
.venv/bin/python scripts/capture_note.py --file /absolute/path/to/accepted-note.md
# Add --day=25_03_2026 for a backfill.
```

It preserves the body, calls unattended capture once, and returns JSON with a verified file and section reference. Empty input reports `no_change`. Failures report `not_started` or `uncertain`; inspect uncertain writes before retrying. User acceptance stays in the skill workflow.

## Development

[Specification.md](docs/Specification.md) is the behavior authority. [Requirements.md](docs/Requirements.md) is the feature index. [Design.md](docs/Design.md) describes module boundaries. See [Testing.md](docs/Testing.md) for checks and evidence limits, and [AGENTS.md](AGENTS.md) for contributor instructions.

```bash
make deps
make test
make check-install
.venv/bin/python scripts/specification/check_consistency.py --output docs/specification/evidence.json
.venv/bin/python scripts/conformance/check_implementation.py --render-docs
```

Passing checks cover their recorded scope. They do not establish full conformance or universal correctness.
