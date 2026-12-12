"""Acceptance properties; see docs/Testing.md for catalog and contract mappings."""

import asyncio
from types import SimpleNamespace

import pytest

from diary_agent_app import commands, core, ui, viewer
from diary_agent_app.markdown import read_markdown
from diary_agent_app.service import DiaryAgent


def test_unattended_capture_preserves_exact_input_and_duplicates(
    tmp_path, monkeypatch
):
    """CAP-06/10/11/13: unconsented saves use exact string equality."""
    monkeypatch.setattr(commands.sys.stdin, "isatty", lambda: False)
    agent = DiaryAgent(tmp_path)
    text = "  Ω note  \n- [ ] Call tomorrow [priority: unusual]  \n\n"
    for _ in range(2):
        assert commands.run_capture(agent, text, "31_12_2026") == 0
    saved = read_markdown(tmp_path / "31_12_2026.md")
    assert saved.count(text) == 2
    assert len(agent.parse_day_sections(tmp_path / "31_12_2026.md")) == 2






@pytest.mark.parametrize("newline", ["\n", "\r\n"])
@pytest.mark.parametrize("action", ["edit", "delete"])
def test_section_mutation_preserves_all_outside_bytes(tmp_path, newline, action):
    """VIEW-08/09, D-06: independent prefix/suffix oracle, exact UTF-8 bytes."""
    agent = DiaryAgent(tmp_path)
    path = tmp_path / "01_01_2027.md"
    prefix = newline.join(["Preamble Ω  ", "## 09:00", "", "first  ", "", ""])
    header = "## 10:00" + newline
    target = newline + "old" + newline * 2
    suffix = "## 11:00" + newline * 2 + "last  "
    path.write_bytes((prefix + header + target + suffix).encode())
    if action == "edit":
        body = "  New Ω\n- [ ] tomorrow  "
        agent.update_section(path, "10:00", body)
        actual = path.read_bytes()
        assert actual.startswith((prefix + header).encode())
        assert actual.endswith(suffix.encode())
        assert body.encode() in actual
    else:
        commands.get_htfs_adapter(tmp_path)
        agent.delete_section(path, "10:00")
        assert path.read_bytes() == (prefix + suffix).encode()


@pytest.mark.parametrize("action", ["edit", "delete", "tag"])
def test_duplicate_section_identity_blocks_mutations(tmp_path, action):
    """DATA-08: duplicate IDs remain viewable but cannot identify a mutation."""
    path = tmp_path / "01_01_2027.md"
    original = b"## 10:00\n\nfirst\n## 10:00\n\nsecond\n"
    path.write_bytes(original)
    agent = DiaryAgent(tmp_path)
    sections = agent.parse_day_sections(path)
    assert len(sections) == 2
    with pytest.raises(RuntimeError, match="Ambiguous"):
        if action == "edit":
            agent.update_section(path, "10:00", "replacement")
        elif action == "delete":
            agent.delete_section(path, "10:00")
        else:
            agent.set_section_tags(sections[0], [])
    assert path.read_bytes() == original
    assert not (tmp_path / ".tagfs.db").exists()


def test_navigation_orders_calendar_dates_and_excludes_invalid_files(tmp_path):
    """DATA-06/VIEW-03: TotalOrder le maps dates, observed through ordered paths.

    urn:csabs:operation/TotalOrder-basis-le; TotalOrder-transitive.
    Three dates include year/month boundaries. Filename
    lexical order is deliberately different; expected order is literal.
    """
    ordered = ["31_12_2025.md", "01_01_2026.md", "02_02_2026.md"]
    for name in ordered + ["notes.md", "31_02_2026.md", "1_01_2026.md"]:
        (tmp_path / name).write_text("- [ ] keep history\n")
    nested = tmp_path / "03_02_2026.md"
    nested.mkdir()
    (nested / "hidden.md").write_text("- [ ] nested task\n")
    agent = DiaryAgent(tmp_path)
    assert [p.name for p in agent.dated_diary_files()] == ordered
    assert [o.file_path.name for o in agent.entry_options()] == ordered[::-1]
    assert agent.latest_diary_file().name == ordered[-1]
    for index, name in enumerate(ordered):
        for step in [-1, 1]:
            result = agent.adjacent_entry(tmp_path / name, step)
            neighbor = index + step
            assert (result[0] if result else None) == (
                ordered[neighbor] if 0 <= neighbor < 3 else None
            )
    assert len(agent.scan_pending_tasks()) == 6


@pytest.mark.parametrize(
    "day",
    ["31_02_2026", "00_01_2026", "2026-01-01", "1_01_2026", "9999999999999999999"],
)
def test_invalid_day_is_rejected(day):
    """DATA-04: syntax, calendar validity and representable range are guards."""
    with pytest.raises(RuntimeError):
        core.parse_explicit_day_input(day)


def test_todo_completion_changes_only_selected_state_and_rejects_stale_batch(tmp_path):
    """TODO-03/10: exact source snapshots guard a whole completion batch."""
    first = tmp_path / "notes.md"
    second = tmp_path / "01_01_2027.md"
    raw = b"Preamble\r\n  - [ ] Call tomorrow [priority: odd]  \r\n- [ ] Other"
    first.write_bytes(raw)
    second.write_text("- [ ] Second\n")
    agent = DiaryAgent(tmp_path)
    tasks = agent.scan_pending_tasks()
    selected = next(task for task in tasks if task.file_path == first)
    assert agent.mark_tasks_complete([selected, selected]) == 1
    assert first.read_bytes() == raw.replace(b"[ ]", b"[x]", 1)
    assert agent.toggle_todo(first, 2) is not None
    assert first.read_bytes() == raw
    tasks = agent.scan_pending_tasks()
    second.write_text("external change\n- [ ] Second\n")
    with pytest.raises(RuntimeError, match="reselect"):
        agent.mark_tasks_complete(tasks)
    assert first.read_bytes() == raw
    assert second.read_text() == "external change\n- [ ] Second\n"


def test_unattended_todos_lists_without_prompting_or_mutating(
    tmp_path, monkeypatch, capsys
):
    """TODO-09: redirected input is a read-only observation."""
    path = tmp_path / "notes.md"
    path.write_text("- [ ] Call tomorrow\n")
    monkeypatch.setattr(commands.sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda *a: pytest.fail("unattended prompt"))
    assert commands.run_todos(DiaryAgent(tmp_path)) == 0
    assert "Call tomorrow" in capsys.readouterr().out
    assert path.read_text() == "- [ ] Call tomorrow\n"


@pytest.mark.parametrize("selection", ["1,9", "0", "-1", "1,no", "1,"])
def test_invalid_todo_selection_rejects_entire_batch(tmp_path, monkeypatch, selection):
    """TODO-03: invalid or out-of-range selections never partially apply."""
    path = tmp_path / "notes.md"
    path.write_text("- [ ] Call\n")
    monkeypatch.setattr(commands.sys.stdin, "isatty", lambda: True)

    def no_toolkit():
        raise RuntimeError("not installed")

    monkeypatch.setattr(ui, "require_prompt_toolkit", no_toolkit)
    monkeypatch.setattr("builtins.input", lambda *a: selection)
    assert commands.run_todos(DiaryAgent(tmp_path)) == 1
    assert path.read_text() == "- [ ] Call\n"




def press(bindings, event, *keys):
    """Drive real prompt_toolkit bindings without a live terminal."""
    bindings.get_bindings_for_keys(keys)[-1].handler(event)




@pytest.mark.parametrize(
    "selection,expected", [(None, ["Old"]), ([], []), (["New"], ["New"])]
)
def test_viewer_tag_cancel_clear_replace_are_distinct(
    tmp_path, monkeypatch, selection, expected
):
    """TAG-07: OptionType none/some/case maps None versus present lists.

    urn:csabs:axiom/option-case-none and option-case-some. Observation is the
    actual persisted HTFS association set, not callback invocation counts.
    """
    path = tmp_path / "01_01_2027.md"
    path.write_text("## 10:00\n\nA note\n")
    agent = DiaryAgent(tmp_path)
    section = agent.section_for_id(path.name + "#10:00")
    commands.get_htfs_adapter(tmp_path)
    agent.set_section_tags(section, ["Old"])

    async def in_terminal(callback):
        return callback()

    monkeypatch.setattr(viewer, "run_in_terminal", in_terminal)
    monkeypatch.setattr(viewer, "prompt_for_section_tags", lambda *a, **k: selection)

    def run(app, **kwargs):
        event = SimpleNamespace(app=app)
        binding = app.key_bindings.get_bindings_for_keys(("t",))[-1]
        asyncio.run(binding.handler(event))

    monkeypatch.setattr(viewer.Application, "run", run)
    viewer.show_diary_entry(
        path.name,
        path.read_text(),
        get_tags=lambda title: agent.get_section_tags(tmp_path / title),
        get_all_tags=lambda: (["Old", "New"], [], []),
        set_tags=lambda title, heading, tags: agent.set_section_tags(section, tags),
    )
    assert agent.get_section_tags(path)["10:00"] == expected


def test_editor_capture_saves_final_buffer_without_postprocessing(
    tmp_path, monkeypatch
):
    """CAP-02/06/07: final draft stays verbatim."""
    agent = DiaryAgent(tmp_path)
    final = "  Ω draft  \n- [ ] Call tomorrow  \n\n"

    def editor(**kwargs):
        return final, []

    monkeypatch.setattr(commands, "launch_editor", editor)
    monkeypatch.setattr(commands, "prompt_for_section_tags", lambda *a, **k: None)
    assert commands.run_capture(agent, day_text="01_01_2027") == 0
    assert read_markdown(tmp_path / "01_01_2027.md").endswith(final)


@pytest.mark.parametrize(
    "raw,confirmed,expected",
    [
        (None, False, None),
        ("", False, []),
        ("Existing", False, ["Existing"]),
        ("New", False, None),
        ("New", True, ["New"]),
    ],
)
def test_tag_prompt_requires_explicit_creation_consent(
    monkeypatch, raw, confirmed, expected
):
    """TAG-03/07: cancel, accepted-empty, existing and confirmed-new results."""
    monkeypatch.setattr(ui.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(ui, "_tag_input_dialog", lambda *a: raw)
    monkeypatch.setattr(
        ui, "button_dialog", lambda **k: SimpleNamespace(run=lambda **kw: confirmed)
    )
    assert ui.prompt_for_section_tags(["Existing"], [], ["Existing"]) == expected


def test_viewer_is_read_only_and_boundary_navigation_is_noop(tmp_path, monkeypatch):
    """VIEW-02/03: drive actual bindings and inspect the presented document."""
    from prompt_toolkit.buffer import EditReadOnlyBuffer

    early = tmp_path / "31_12_2026.md"
    late = tmp_path / "01_01_2027.md"
    early.write_text("Earlier")
    late.write_text("Later")
    agent = DiaryAgent(tmp_path)

    def run(app, **kwargs):
        event = SimpleNamespace(app=app)
        buffer = app.layout.current_buffer
        with pytest.raises(EditReadOnlyBuffer):
            buffer.insert_text("accidental typing")
        for key, expected in [
            ("[", "Earlier"),
            ("]", "Later"),
            ("]", "Later"),
            ("[", "Earlier"),
        ]:
            press(app.key_bindings, event, key)
            assert buffer.text == expected

    monkeypatch.setattr(viewer.Application, "run", run)
    viewer.show_diary_entry(
        early.name,
        early.read_text(),
        previous_entry=lambda title: agent.adjacent_entry(tmp_path / title, -1),
        next_entry=lambda title: agent.adjacent_entry(tmp_path / title, 1),
    )




@pytest.mark.parametrize("terminal", [False, True])
def test_text_capture_is_verbatim_in_each_input_mode(tmp_path, monkeypatch, terminal):
    """CAP-09/10/13: terminal presence cannot change supplied content or prompt."""
    monkeypatch.setattr(commands.sys.stdin, "isatty", lambda: terminal)
    def unexpected(*args, **kwargs):
        raise AssertionError("Text capture must not open a prompt")
    monkeypatch.setattr(commands, "launch_editor", unexpected)
    monkeypatch.setattr(commands, "prompt_for_section_tags", unexpected)
    text = "  Ω $() `literal`\n- [ ] Tomorrow [priority: legacy]  \n"
    assert commands.run_capture(DiaryAgent(tmp_path), text, "31_12_2026") == 0
    assert read_markdown(tmp_path / "31_12_2026.md").endswith("\n\n" + text)


def test_retired_cli_actions_are_usage_errors():
    """CLI-01/D-13: removed actions cannot silently select another workflow."""
    from diary_agent_app.cli import build_parser
    for argv in (["--model", "anything"], ["tags", "suggest", "01_01_2027", "10:00"]):
        with pytest.raises(SystemExit) as result:
            build_parser().parse_args(argv)
        assert result.value.code == 2


def test_tag_filter_rejects_foreign_nested_and_symlink_resources(tmp_path, monkeypatch):
    """TAG-02/SEARCH-02: resource identity includes the diary boundary, not just a basename."""
    from diary_agent_app.htfs_adapter import HTFSAdapter
    root = tmp_path / "diary"
    root.mkdir()
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    name = "01_01_2027.md"
    (root / name).write_text("## 10:00\n\nLocal\n")
    (foreign / name).write_text("## 10:00\n\nForeign\n")
    nested = root / "nested"
    nested.mkdir()
    (nested / name).write_text("## 10:00\n\nNested\n")
    (root / "alias.md").symlink_to(foreign / name)
    adapter = HTFSAdapter(root)
    resources = [str(foreign / name), str(nested / name), str(root / "alias.md"), name]
    for path in resources:
        assert adapter.section_id_from_resource_path(path + "#10:00") is None
    assert adapter.section_id_from_resource_path(str(root / name) + "#10:00") == name + "#10:00"
    agent = DiaryAgent(root)
    monkeypatch.setattr(adapter, "query_resource_paths", lambda expr: [str(foreign / name) + "#10:00"])
    assert commands._section_ids_for_tag_expression(agent, adapter, "Topic") == set()
