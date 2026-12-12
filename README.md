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
