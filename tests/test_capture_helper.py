"""AGENT-04 boundary tests; actual CLI/storage, controlled child-process dispatch."""
from contextlib import redirect_stdout, redirect_stderr
import io
import subprocess
from types import SimpleNamespace

import pytest
from scripts import capture_note as helper
from diary_agent_app import cli, core


@pytest.fixture
def capture_env(tmp_path, monkeypatch):
    diary = tmp_path / 'diary'
    diary.mkdir()
    home = tmp_path / 'home'
    config = home / '.config/diary_agent/config.txt'
    config.parent.mkdir(parents=True)
    config.write_text('diary_path=' + str(diary) + '\n')
    monkeypatch.setattr(core.Path, 'home', lambda: home)
    calls = []

    def child(args, **kwargs):
        # Observe process contract independently of helper verification.
        assert kwargs['stdin'] == subprocess.DEVNULL
        assert kwargs['shell'] is False
        calls.append(args)
        out, err = io.StringIO(), io.StringIO()
        with monkeypatch.context() as scope, redirect_stdout(out), redirect_stderr(err):
            scope.setattr(cli.sys, 'stdin', io.StringIO())
            code = cli.main(args[2:])
        return SimpleNamespace(returncode=code, stdout=out.getvalue(), stderr=err.getvalue())

    monkeypatch.setattr(helper.subprocess, 'run', child)
    return diary, calls


@pytest.mark.parametrize('raw', [
    b'--literal $(touch impossible) `echo x` \'quoted\'\nnext',
    'தமிழ் café\r\n- [ ] task  \r\n'.encode(),
    b'one\n\n',
])
def test_capture_exact_body_and_observed_section(tmp_path, capture_env, raw):
    """AGENT-04/CAP-10; Function.identity: raw argument and saved body equal input."""
    diary, calls = capture_env
    old = b'## 01:00\n\nold\r\n'
    target = diary / '01_12_2026.md'
    target.write_bytes(old)
    note = tmp_path / 'approved.md'
    note.write_bytes(raw)
    report, code = helper.capture_file(note, '01_12_2026')
    assert code == 0 and report['status'] == 'saved'
    assert len(calls) == 1 and calls[0][-1] == '--text=' + raw.decode()
    section = report['section_id'].split('#', 1)[1]
    expected = old + b'\n## ' + section.encode() + b'\n\n' + raw
    if not raw.endswith(b'\n'):
        expected += b'\n'
    assert target.read_bytes() == expected
    assert report['file'] == str(target) and report['verified'] is True


def test_empty_body_is_no_change(tmp_path, capture_env):
    """AGENT-04; HoareTriple: terminating empty input leaves content unchanged."""
    diary, calls = capture_env
    note = tmp_path / 'empty.md'
    note.write_bytes(b' \r\n\t')
    report, code = helper.capture_file(note, '0')
    assert (code, report['status']) == (0, 'no_change')
    assert len(calls) == 1
    assert calls[0][-2] == '--day=' + core.parse_explicit_day_input('0')
    assert not list(diary.glob('*.md'))


@pytest.mark.parametrize('raw,day', [(b'bad\xff', '0'), (b'a\0b', '0'), (b'note', '31_02_2026')])
def test_reject_input_before_capture(tmp_path, capture_env, raw, day):
    """AGENT-04/DATA-04; HoareTriple precondition: invalid inputs cause no invocation."""
    diary, calls = capture_env
    note = tmp_path / 'bad.md'
    note.write_bytes(raw)
    report, code = helper.capture_file(note, day)
    assert code != 0 and report['status'] == 'not_started'
    assert calls == [] and not list(diary.glob('*.md'))


@pytest.mark.parametrize('failure', ['after_write', 'old_duplicate', 'changed_prefix', 'interrupt'])
def test_uncertainty_never_replays_capture(tmp_path, capture_env, monkeypatch, failure):
    """AGENT-04/PERSIST-02; HoareTriple: failure/invalid observation never claims save or replays."""
    diary, _ = capture_env
    target = diary / '01_12_2026.md'
    old = b'## 01:00\n\nidentical\n'
    target.write_bytes(old)
    note = tmp_path / 'approved.md'
    note.write_bytes(b'identical')
    calls = []

    def child(*args, **kwargs):
        calls.append(args)
        if failure == 'interrupt':
            raise KeyboardInterrupt
        if failure == 'after_write':
            target.write_bytes(old + b'\n## 02:00\n\nidentical\n')
        if failure == 'changed_prefix':
            target.write_bytes(old.replace(b'01:00', b'00:00') + b'\n## 02:00\n\nidentical\n')
        return SimpleNamespace(returncode=1 if failure == 'after_write' else 0, stdout='', stderr='failure')

    monkeypatch.setattr(helper.subprocess, 'run', child)
    report, code = helper.capture_file(note, '01_12_2026')
    assert len(calls) == 1
    assert code != 0 and report['status'] == 'uncertain'
    assert 'section_id' not in report and 'retry' in report['next_step']


def test_missing_input_json(tmp_path, capture_env, capsys):
    """AGENT-04; not-started JSON result gives no false save indication."""
    import json
    _, calls = capture_env
    assert helper.main(['--file', str(tmp_path / 'absent.md')]) == 1
    assert json.loads(capsys.readouterr().out)['status'] == 'not_started'
    assert calls == []


def test_missing_config_does_not_prompt(tmp_path, capture_env):
    """AGENT-04/CFG-03; missing setup causes no child process or diary mutation."""
    _, calls = capture_env
    config = core.Path.home() / '.config/diary_agent/config.txt'
    config.unlink()
    note = tmp_path / 'note.md'
    note.write_text('body')
    report, code = helper.capture_file(note, '0')
    assert code != 0 and report['status'] == 'not_started'
    assert calls == [] and not config.exists()


def test_process_cannot_start(tmp_path, capture_env, monkeypatch):
    """AGENT-04; process startup failure is distinct from uncertain completion."""
    _, calls = capture_env
    note = tmp_path / 'note.md'
    note.write_text('body')

    def fail(*args, **kwargs):
        raise OSError('argument list too long')

    monkeypatch.setattr(helper.subprocess, 'run', fail)
    report, code = helper.capture_file(note, '0')
    assert code != 0 and report['status'] == 'not_started'
    assert calls == []


def test_real_process_capture(tmp_path):
    """AGENT-04; real child process, isolated test home, exact stored result and JSON."""
    import json
    import os
    import sys
    from pathlib import Path
    diary = tmp_path / 'diary'
    diary.mkdir()
    fixture_home = tmp_path / 'home'
    config = fixture_home / '.config/diary_agent/config.txt'
    config.parent.mkdir(parents=True)
    config.write_text('diary_path=' + str(diary) + '\n')
    note = tmp_path / 'approved note.md'
    raw = '-- literal $(false) `false`\r\nதமிழ்\n'.encode()
    note.write_bytes(raw)
    # HOME is isolated only in this child-test environment, never the agent shell.
    child_environment = dict(os.environ, HOME=str(fixture_home))
    result = subprocess.run([sys.executable, str(helper.ROOT / 'scripts/capture_note.py'),
                             '--file', str(note), '--day=01_12_2026'],
                            env=child_environment, stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr + result.stdout
    report = json.loads(result.stdout)
    assert report['status'] == 'saved' and report['verified'] is True
    assert Path(report['file']) == diary / '01_12_2026.md'
    heading = report['section_id'].split('#', 1)[1].encode()
    assert Path(report['file']).read_bytes() == b'## ' + heading + b'\n\n' + raw
