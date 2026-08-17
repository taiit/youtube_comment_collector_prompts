from pathlib import Path
from uuid import uuid4

import pytest

from youtube_collector.config import DEFAULT_KEYWORD, load_keywords, positive_int


def workspace() -> Path:
    path = Path(".test-artifacts") / uuid4().hex
    path.mkdir(parents=True)
    return path


def test_missing_and_empty_input() -> None:
    path = workspace() / "input" / "keywords.txt"
    assert load_keywords(path) == [DEFAULT_KEYWORD]
    path.write_text("\n \n", encoding="utf-8")
    assert load_keywords(path) == [DEFAULT_KEYWORD]


def test_duplicate_keywords() -> None:
    path = workspace() / "keywords.txt"; path.write_text("one\none\n two \n", encoding="utf-8")
    assert load_keywords(path) == ["one", "two"]


@pytest.mark.parametrize("value", ["0", "-1", "x"])
def test_invalid_top_n(value: str) -> None:
    with pytest.raises(ValueError): positive_int(value)
