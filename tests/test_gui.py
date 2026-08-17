import sys
import subprocess

import pytest

from youtube_collector.gui import GuiOptions, build_cli_command, utf8_subprocess_environment


def test_gui_builds_default_command() -> None:
    command = build_cli_command(GuiOptions())
    assert command[:3] == [sys.executable, "-m", "youtube_collector"]
    assert command[command.index("--top-n") + 1] == "5"
    assert "--resume" not in command


def test_gui_resume_headed_command() -> None:
    command = build_cli_command(GuiOptions(headed=True), resume=True)
    assert command[-2:] == ["--headed", "--resume"]


def test_gui_validate_and_reject_invalid_n() -> None:
    assert build_cli_command(GuiOptions(), validate_only=True)[-1] == "--validate-only"
    with pytest.raises(ValueError):
        build_cli_command(GuiOptions(top_n="0"))


def test_gui_forces_utf8_child_output() -> None:
    environment = utf8_subprocess_environment()
    assert environment["PYTHONUTF8"] == "1"
    assert environment["PYTHONIOENCODING"] == "utf-8"
    expected = "Kim cương — bình luận tiếng Việt"
    output = subprocess.check_output(
        [sys.executable, "-c", f"print({expected!r})"],
        env=environment,
        text=True,
        encoding="utf-8",
    )
    assert output.strip() == expected
