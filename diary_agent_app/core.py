from __future__ import annotations

import re
import sys
import datetime as dt
from pathlib import Path
from typing import Iterable, Sequence

from .models import AppConfig

TODO_RE = re.compile(r"^(?P<indent>\s*)- \[(?P<state>[ xX])\] (?P<text>.+?)\s*$")
TODO_METADATA_SUFFIX_RE = re.compile(
    r"\s*\[(?P<field>due|priority):\s*(?P<value>[^\]]+)\]\s*$",
    re.IGNORECASE,
)
DATE_FMT = "%d_%m_%Y"
CONFIG_RELATIVE_PATH = Path(".config") / "diary_agent" / "config.txt"


def format_diary_date(day: dt.date) -> str:
    return f"{day.day:02d}_{day.month:02d}_{day.year:04d}"


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def parse_todo_details(text: str) -> tuple[str, str | None, str | None]:
    base_text = text.strip()
    due: str | None = None
    priority: str | None = None

    while True:
        match = TODO_METADATA_SUFFIX_RE.search(base_text)
        if match is None:
            break

        field = match.group("field").lower()
        value = match.group("value").strip()
        base_text = base_text[: match.start()].rstrip()

        if field == "due":
            due = value
        elif field == "priority":
            priority = value

    return base_text, due, priority


def todo_with_state(line: str, state: str) -> str:
    """Change only the checkbox character, retaining source text and endings."""
    match = TODO_RE.match(line)
    if match is None:
        raise RuntimeError("The selected line is no longer a TODO.")
    start, end = match.span("state")
    return line[:start] + state + line[end:]


def config_file_path(home: Path | None = None) -> Path:
    base = home if home is not None else Path.home()
    return base / CONFIG_RELATIVE_PATH


def default_htfs_path() -> Path:
    """The mandatory backend ships at the repository's pinned submodule path."""
    return Path(__file__).resolve().parents[1] / "deps" / "HTFS"


def parse_config_text(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def write_config(
    config_path: Path,
    diary_dir: Path,
) -> None:
    config_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"diary_path={diary_dir}"]
    config_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def prompt_for_config_entries(config_path: Path, stdin=None) -> AppConfig:
    stdin = stdin if stdin is not None else sys.stdin
    if not stdin.isatty():
        raise RuntimeError(
            f"Missing or invalid config at {config_path}. Create it with 'diary_path='."
        )

    print(f"Config file required: {config_path}")
    print(
        "Populate the diary storage location to continue. HTFS is bundled with the app."
    )
    while True:
        diary_answer = input("Diary folder path: ").strip()
        if not diary_answer:
            print("Diary folder path is required.")
            continue
        diary_dir = Path(diary_answer).expanduser()
        write_config(config_path, diary_dir)
        return AppConfig(
            diary_dir=diary_dir,
        )


def load_or_initialize_config(home: Path | None = None, stdin=None) -> AppConfig:
    config_path = config_file_path(home=home)
    if not config_path.exists():
        return prompt_for_config_entries(config_path, stdin=stdin)

    values = parse_config_text(config_path.read_text(encoding="utf-8"))
    diary_path = values.get("diary_path", "").strip()
    # Legacy htfs_path entries are ignored; the bundled backend is authoritative.
    if not diary_path:
        return prompt_for_config_entries(config_path, stdin=stdin)

    return AppConfig(
        diary_dir=Path(diary_path).expanduser(),
    )


def split_chunks(text: str) -> Iterable[str]:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    if blocks:
        return blocks
    return [line.strip() for line in text.splitlines() if line.strip()]


def overlap_count(text: str, tokens: Sequence[str]) -> int:
    words = set(tokenize(text))
    return sum(1 for token in tokens if token in words)


def score_text(text: str, tokens: Sequence[str]) -> int:
    lowered = text.lower()
    return sum(3 if token in lowered else 0 for token in tokens) + overlap_count(
        text, tokens
    )


def parse_explicit_day_input(day_text: str) -> str:
    normalized = day_text.strip()

    # Try parsing as a relative date (e.g., -1, +2, 0)
    if re.fullmatch(r"[-+]?\d+", normalized):
        try:
            days_offset = int(normalized)
            target_date = dt.date.today() + dt.timedelta(days=days_offset)
            return format_diary_date(target_date)
        except (ValueError, OverflowError):
            pass

    if not re.fullmatch(r"\d{2}_\d{2}_\d{4}", normalized):
        raise RuntimeError(
            "Invalid day format. Use dd_mm_yyyy, or relative days like -1, +1, 0."
        )
    try:
        dt.datetime.strptime(normalized, DATE_FMT)
    except ValueError as exc:
        raise RuntimeError(
            "Invalid calendar date. Use a valid dd_mm_yyyy day."
        ) from exc
    return normalized


def date_for_diary_file(path: Path) -> dt.date | None:
    if re.fullmatch(r"[0-9]{2}_[0-9]{2}_[0-9]{4}", path.stem) is None:
        return None
    try:
        return dt.datetime.strptime(path.stem, DATE_FMT).date()
    except ValueError:
        return None


def format_entry_title(day_text: str) -> str:
    try:
        parsed = dt.datetime.strptime(day_text, DATE_FMT)
    except ValueError:
        return day_text
    return parsed.strftime("%d %b %Y")


def build_entry_search_text(day_text: str, title: str) -> str:
    variants = [
        day_text.lower(),
        day_text.replace("_", "").lower(),
        day_text.replace("_", " ").lower(),
        " ".join(reversed(day_text.split("_"))).lower(),
        title.lower(),
    ]
    return " ".join(dict.fromkeys(variants))


def resource_tags_for_specs(tags: Sequence[str]) -> list[str]:
    return [tag.rsplit("/", 1)[-1] for tag in tags if tag]
