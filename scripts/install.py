#!/usr/bin/env python3
"""Install Diary Agent in its own virtual environment."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    subprocess.run([str(arg) for arg in args], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check an existing installation without changing it')
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.exit(1, 'Diary Agent needs Python 3.10 or later. Run this script with a supported Python.\n')
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    try:
        if not args.check:
            if shutil.which('git') is None:
                raise RuntimeError('Git is missing. Install Git, then run this installer again.')
            # Use the recorded gitlink. Never follow the upstream branch.
            run(['git', 'submodule', 'update', '--init', '--recursive'])
            if not (ROOT / 'deps/HTFS/pyproject.toml').is_file():
                raise RuntimeError('Bundled HTFS is missing. Use a Git clone with its pinned submodule.')
            if not python.exists():
                run([sys.executable, '-m', 'venv', ROOT / '.venv'])
            run([python, '-m', 'pip', 'install', '-r', ROOT / 'requirements.txt'])
        if not python.exists():
            raise RuntimeError('The .venv interpreter is missing. Run python3 scripts/install.py first.')
        run([python, '-m', 'pip', 'check'])
        run([python, '-c', 'from diary_agent_app.htfs_adapter import HTFSAdapter; HTFSAdapter.require_backend(); from diary_agent_app.cli import build_parser; build_parser().parse_args(["capture", "--text=check"])'])
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'Installation failed: {exc}', file=sys.stderr)
        print('Check Python venv/pip support, Git submodule access, and package-index access. Then rerun scripts/install.py.', file=sys.stderr)
        return 1
    print('Installation checked. Run .venv/bin/python diary_agent.py --help')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
