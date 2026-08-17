from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

VIDEO_FIELDS = ["keyword", "rank", "video_id", "title", "url", "channel", "published_text", "view_count_text"]
COMMENT_FIELDS = ["video_id", "comment_id", "parent_comment_id", "author", "text", "like_count", "published_text", "is_reply", "depth", "video_url", "permalink", "collected_at"]


def _atomic_json(path: Path, value: Any) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


class Storage:
    def __init__(self, directory: Path) -> None:
        self.directory = directory
        directory.mkdir(parents=True, exist_ok=True)
        self.checkpoint_path = directory / "checkpoint.json"
        self.videos: list[dict[str, Any]] = []
        self.comments: list[dict[str, Any]] = []
        self.checkpoint: dict[str, Any] = {"schema_version": 1, "keywords": {}, "videos": {}, "updated_at": None}

    def load(self) -> None:
        for name, target in (("videos.json", self.videos), ("comments.json", self.comments)):
            path = self.directory / name
            if path.exists():
                target.extend(json.loads(path.read_text(encoding="utf-8")))
        if self.checkpoint_path.exists():
            self.checkpoint = json.loads(self.checkpoint_path.read_text(encoding="utf-8"))

    def persist(self) -> None:
        self.videos = list({v["video_id"]: v for v in self.videos}.values())
        self.comments = list({c["comment_id"]: c for c in self.comments}.values())
        self._write_dataset("videos", self.videos, VIDEO_FIELDS)
        self._write_dataset("comments", self.comments, COMMENT_FIELDS)
        self.checkpoint["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.checkpoint["counts"] = {"videos": len(self.videos), "comments": len(self.comments), "replies": sum(bool(c["is_reply"]) for c in self.comments)}
        _atomic_json(self.checkpoint_path, self.checkpoint)

    def _write_dataset(self, stem: str, rows: list[dict[str, Any]], fields: list[str]) -> None:
        _atomic_json(self.directory / f"{stem}.json", rows)
        csv_tmp = self.directory / f"{stem}.csv.tmp"
        with csv_tmp.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader(); writer.writerows(rows)
        os.replace(csv_tmp, self.directory / f"{stem}.csv")
        arrays = {field: [row.get(field) for row in rows] for field in fields}
        table = pa.table(arrays)
        parquet_tmp = self.directory / f"{stem}.parquet.tmp"
        pq.write_table(table, parquet_tmp)
        os.replace(parquet_tmp, self.directory / f"{stem}.parquet")
