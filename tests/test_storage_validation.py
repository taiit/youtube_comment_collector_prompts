from pathlib import Path
from uuid import uuid4

from youtube_collector.storage import Storage
from youtube_collector.validation import validate_output


def test_empty_real_output_fails_quality() -> None:
    directory = Path(".test-artifacts") / uuid4().hex
    store = Storage(directory); store.persist()
    errors = validate_output(directory)
    assert "video dataset is empty" in errors
    assert "comment dataset is empty" in errors


def test_no_replies_is_valid_when_comments_are_real() -> None:
    directory = Path(".test-artifacts") / uuid4().hex
    store = Storage(directory)
    store.videos.append({
        "keyword": "Kim cương", "rank": 1, "video_id": "8PJ3QJMTS7E",
        "title": "Kim cương vỡ trận thanh khoản", "url": "https://www.youtube.com/watch?v=8PJ3QJMTS7E",
        "channel": "VTC NEWS", "published_text": "3 tuần trước", "view_count_text": "17 N lượt xem",
    })
    store.comments.append({
        "video_id": "8PJ3QJMTS7E", "comment_id": "UgxnBOt8jxUo7FkW6lp4AaABAg",
        "parent_comment_id": None, "author": "@VTCNewstintuc", "text": "Vì sao thị trường tiền số như Bitcoin càng sập?",
        "like_count": None, "published_text": "3 tuần trước", "is_reply": False, "depth": 0,
        "video_url": "https://www.youtube.com/watch?v=8PJ3QJMTS7E",
        "permalink": "https://www.youtube.com/watch?v=8PJ3QJMTS7E&lc=UgxnBOt8jxUo7FkW6lp4AaABAg",
        "collected_at": "2026-08-17T13:47:26+00:00",
    })
    store.persist()
    assert validate_output(directory, top_n=1) == []
