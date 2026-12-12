#!/usr/bin/env python3
"""Link Diary Agent skills into Claude Code or Codex user skill directories."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ('diary-capture', 'diary-assist')


def install(agent: str, skills_dir: Path | None = None, dry_run: bool = False) -> None:
    """Preflight all links, then create missing links without replacing anything."""
    if agent not in ('claude', 'codex', 'both'):
        raise ValueError(f'Unknown agent: {agent}')
    if agent == 'both' and skills_dir is not None:
        raise ValueError('--skills-dir requires a single agent')
    roots = {
        'claude': Path.home() / '.claude' / 'skills',
        'codex': Path.home() / '.agents' / 'skills',
    }
    agents = ('claude', 'codex') if agent == 'both' else (agent,)
    links = []
    for name in agents:
        directory = (skills_dir if skills_dir is not None else roots[name]).expanduser().absolute()
        if (directory.exists() or directory.is_symlink()) and not directory.is_dir():
            raise ValueError(f'Skill directory is not a directory: {directory}')
        for skill in SKILLS:
            source = ROOT / 'ai' / 'skills' / skill
            if not (source / 'SKILL.md').is_file():
                raise ValueError(f'Missing source skill: {source / "SKILL.md"}')
            destination = directory / skill
            if destination.is_symlink() and destination.resolve() == source.resolve():
                links.append((source, destination, True))
            elif destination.exists() or destination.is_symlink():
                raise ValueError(f'Conflict; left unchanged: {destination}')
            else:
                links.append((source, destination, False))
    for source, destination, existing in links:
        if existing:
            print(f'Already linked: {destination} -> {source}')
        elif dry_run:
            print(f'Would link: {destination} -> {source}')
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.symlink_to(source, target_is_directory=True)
            print(f'Linked: {destination} -> {source}')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agent', required=True, choices=('claude', 'codex', 'both'))
    parser.add_argument('--skills-dir', type=Path, help='Override the skill directory for one agent')
    parser.add_argument('--dry-run', action='store_true', help='Show planned links without writing')
    args = parser.parse_args()
    if args.agent == 'both' and args.skills_dir is not None:
        parser.error('--skills-dir requires --agent claude or --agent codex')
    try:
        install(args.agent, args.skills_dir, args.dry_run)
    except (OSError, ValueError) as exc:
        print(f'Skill installation failed: {exc}', file=sys.stderr)
        print('Existing entries are never replaced. Inspect any links already reported before rerunning.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
