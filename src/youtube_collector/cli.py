from __future__ import annotations

import argparse
import logging
from pathlib import Path

from .browser import BrowserSession
from .config import Config, load_keywords, positive_int
from .storage import Storage
from .validation import validate_output
from .youtube import YouTubeCollector


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="youtube-comment-collector")
    p.add_argument("--keywords-file", type=Path, default=Path("input/keywords.txt"))
    p.add_argument("--top-n", type=lambda v: positive_int(v), default=5)
    p.add_argument("--output-dir", type=Path, default=Path("output"))
    p.add_argument("--profile-dir", type=Path, default=Path(".browser-profile"))
    p.add_argument("--log-level", choices=("DEBUG", "INFO", "WARNING", "ERROR"), default="INFO")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--headed", action="store_true")
    p.add_argument("--validate-only", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(level=args.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s", handlers=[logging.FileHandler("logs/collector.log", encoding="utf-8"), logging.StreamHandler()])
    if args.validate_only:
        errors = validate_output(args.output_dir, args.top_n)
        for error in errors: logging.error("qa_error %s", error)
        return 1 if errors else 0
    config = Config(args.keywords_file, args.output_dir, args.profile_dir, args.top_n, not args.headed, args.resume)
    keywords = load_keywords(config.keywords_file)
    store = Storage(config.output_dir)
    if config.resume: store.load()
    with BrowserSession(config.profile_dir, config.headless, config.timeout_ms) as browser:
        collector = YouTubeCollector(browser, config.timeout_ms, config.stable_rounds, config.max_scroll_rounds)
        for keyword in keywords:
            cached = [v for v in store.videos if v["keyword"] == keyword]
            videos = cached if len(cached) >= config.top_n else [v.dict() for v in collector.search(keyword, config.top_n)]
            store.videos.extend(videos)
            store.checkpoint["keywords"][keyword] = {"status": "complete" if len(videos) == config.top_n else "shortfall", "requested": config.top_n, "found": len(videos)}
            store.persist()
            for raw in videos:
                vid = raw["video_id"]
                if config.resume and store.checkpoint["videos"].get(vid, {}).get("status") in ("complete", "comments_disabled", "no_comments_observed"):
                    ids = {c["comment_id"] for c in store.comments if c["video_id"] == vid and not c["is_reply"]}
                    store.comments = [c for c in store.comments if c["video_id"] != vid or not c["is_reply"] or c.get("parent_comment_id") in ids]
                    logging.info("resume_skip video_id=%s", vid); continue
                from .models import Video
                def save_progress(partial, video_id=vid):
                    store.comments.extend(c.dict() for c in partial)
                    store.checkpoint["videos"][video_id] = {"status": "in_progress", "comment_count": len(partial)}
                    store.persist()

                comments, state = collector.collect_comments(Video(**raw), save_progress)
                store.comments = [c for c in store.comments if c["video_id"] != vid]
                store.comments.extend(c.dict() for c in comments)
                store.checkpoint["videos"][vid] = {**state, "comment_count": len(comments)}
                store.persist()
    store.persist()
    errors = validate_output(config.output_dir, config.top_n)
    for error in errors: logging.error("qa_error %s", error)
    return 1 if errors else 0
