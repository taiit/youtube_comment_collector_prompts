from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq


def validate_output(directory: Path, top_n: int | None = None) -> list[str]:
    errors: list[str] = []
    datasets: dict[str, list[dict]] = {}
    for stem in ("videos", "comments"):
        paths = {ext: directory / f"{stem}.{ext}" for ext in ("json", "csv", "parquet")}
        missing = [str(p) for p in paths.values() if not p.exists()]
        if missing:
            errors.append(f"missing files: {missing}"); continue
        try:
            json_rows = json.loads(paths["json"].read_text(encoding="utf-8"))
            with paths["csv"].open(encoding="utf-8-sig", newline="") as handle:
                csv_rows = list(csv.DictReader(handle))
            parquet_rows = pq.read_table(paths["parquet"]).to_pylist()
        except Exception as exc:
            errors.append(f"cannot read {stem}: {exc!r}"); continue
        datasets[stem] = json_rows
        if not (len(json_rows) == len(csv_rows) == len(parquet_rows)):
            errors.append(f"{stem} format counts differ: JSON={len(json_rows)} CSV={len(csv_rows)} Parquet={len(parquet_rows)}")
        id_field = "video_id" if stem == "videos" else "comment_id"
        if len({r.get(id_field) for r in json_rows}) != len(json_rows): errors.append(f"duplicate {id_field}")
    videos, comments = datasets.get("videos", []), datasets.get("comments", [])
    if not videos: errors.append("video dataset is empty")
    if not comments: errors.append("comment dataset is empty")
    markers = ("dummy", "placeholder", "synthetic", "fake")
    for row in videos + comments:
        identifiers = " ".join(str(row.get(key, "")) for key in ("video_id", "comment_id", "parent_comment_id"))
        if any(marker in identifiers.lower() for marker in markers): errors.append("dummy marker detected in identifier"); break
    for row in videos:
        if not all(row.get(k) for k in ("keyword", "video_id", "title", "url")): errors.append(f"video missing required field: {row}")
    ids = {r.get("comment_id") for r in comments}
    for row in comments:
        if not all(row.get(k) for k in ("video_id", "comment_id", "text", "video_url", "collected_at")): errors.append(f"comment missing required field: {row.get('comment_id')}")
        if row.get("is_reply") and not row.get("parent_comment_id"): errors.append(f"reply missing parent: {row['comment_id']}")
        elif row.get("is_reply") and row["parent_comment_id"] not in ids: errors.append(f"orphan reply: {row['comment_id']}")
    if top_n:
        for keyword, count in Counter(v["keyword"] for v in videos).items():
            if count != top_n: errors.append(f"keyword {keyword!r} has {count} videos, expected {top_n}")
    checkpoint_path = directory / "checkpoint.json"
    if not checkpoint_path.exists(): errors.append("missing checkpoint.json")
    else:
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        expected = checkpoint.get("counts", {})
        actual = {"videos": len(videos), "comments": len(comments), "replies": sum(bool(c.get("is_reply")) for c in comments)}
        if expected != actual: errors.append(f"checkpoint counts differ: {expected} != {actual}")
    return errors
