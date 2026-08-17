from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Video:
    keyword: str
    rank: int
    video_id: str
    title: str
    url: str
    channel: str | None = None
    published_text: str | None = None
    view_count_text: str | None = None

    def dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Comment:
    video_id: str
    comment_id: str
    parent_comment_id: str | None
    author: str | None
    text: str
    like_count: str | None
    published_text: str | None
    is_reply: bool
    depth: int
    video_url: str
    permalink: str
    collected_at: str

    def dict(self) -> dict[str, Any]:
        return asdict(self)
