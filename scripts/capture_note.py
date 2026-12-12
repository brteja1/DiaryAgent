#!/usr/bin/env python3
"""Capture an approved UTF-8 note file through the unattended diary CLI.

Print one JSON result. A failed or unverifiable capture is never replayed.
Run with the repository's .venv interpreter. User acceptance is a skill duty.
"""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Direct script execution starts with scripts/ on sys.path.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from diary_agent_app.core import load_or_initialize_config, parse_explicit_day_input


def read_optional(path: Path) -> bytes | None:
    return path.read_bytes() if path.exists() else None


def capture_file(note: Path, day: str | None) -> tuple[dict, int]:
    """Perform one attempt and verify its observed append without changing it."""
    try:
        raw = note.read_bytes()
        body = raw.decode('utf-8')
        if '\0' in body:
            raise ValueError('NUL is not supported in CLI text arguments.')
        chosen_day = parse_explicit_day_input(day if day is not None else '0')
        config = load_or_initialize_config(stdin=io.StringIO())
        target = (ROOT / config.diary_dir / (chosen_day + '.md')).resolve()
        before = read_optional(target)
    except (OSError, ValueError, RuntimeError) as exc:
        return {'status': 'not_started', 'error': str(exc)}, 1

    args = [sys.executable, str(ROOT / 'diary_agent.py'), 'capture',
            '--day=' + chosen_day, '--text=' + body]
    try:
        result = subprocess.run(args, cwd=ROOT, stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, encoding='utf-8',
                                errors='replace', shell=False)
    except OSError as exc:
        return {'status': 'not_started', 'error': str(exc)}, 1
    except KeyboardInterrupt:
        return uncertain(target, 'Interrupted. The child may have written content.', 130)
    if result.returncode:
        return uncertain(target, result.stdout + result.stderr, result.returncode)
    try:
        after = read_optional(target)
        if not body.strip():
            if after == before:
                return {'status': 'no_change', 'file': str(target)}, 0
            return uncertain(target, 'Empty capture changed the day file.', 1)
        prefix = before or b''
        if after is not None and after.startswith(prefix):
            appended = after[len(prefix):]
            separator = (b'' if not prefix or prefix.endswith(b'\n\n')
                         else b'\n' if prefix.endswith(b'\n') else b'\n\n')
            ending = b'' if raw.endswith(b'\n') else b'\n'
            match = re.fullmatch(
                re.escape(separator) + rb'## ([0-9]{2}:[0-9]{2}(?::[0-9]+)?)\n\n'
                + re.escape(raw) + ending, appended)
            if match:
                return {'status': 'saved', 'file': str(target),
                        'section_id': target.name + '#' + match.group(1).decode('ascii'),
                        'verified': True}, 0
    except OSError as exc:
        return uncertain(target, str(exc), 1)
    return uncertain(target, 'Could not verify one exact append against the file snapshot.', 1)


def uncertain(target: Path, detail: str, code: int) -> tuple[dict, int]:
    return {'status': 'uncertain', 'file': str(target), 'detail': detail,
            'next_step': 'Inspect the day file and diary_agent.py recovery list/show before retrying. Do not repeat capture blindly.'}, code if code > 0 else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', required=True, type=Path, help='Approved UTF-8 note file; no trimming or newline conversion')
    parser.add_argument('--day', help='DD_MM_YYYY or relative integer; defaults to today')
    args = parser.parse_args(argv)
    report, code = capture_file(args.file, args.day)
    print(json.dumps(report, ensure_ascii=False))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
