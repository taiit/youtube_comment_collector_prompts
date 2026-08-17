from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

DEFAULT_KEYWORD = "Kim cương"


def positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError("must be an integer") from exc
    if parsed <= 0:
        raise ValueError("must be greater than zero")
    return parsed


def load_keywords(path: Path) -> list[str]:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_KEYWORD + "\n", encoding="utf-8")
        return [DEFAULT_KEYWORD]
    values = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    values = list(dict.fromkeys(values))
    if not values:
        path.write_text(DEFAULT_KEYWORD + "\n", encoding="utf-8")
        return [DEFAULT_KEYWORD]
    return values


@dataclass(frozen=True)
class Config:
    keywords_file: Path
    output_dir: Path
    profile_dir: Path
    top_n: int = 5
    headless: bool = True
    resume: bool = False
    timeout_ms: int = 45_000
    stable_rounds: int = 4
    max_scroll_rounds: int = 120
