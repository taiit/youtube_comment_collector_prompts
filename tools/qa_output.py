from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq


def normalized(row: dict, fields: list[str]) -> tuple[str, ...]:
    values: list[str] = []
    for field in fields:
        value = row.get(field)
        if value is None:
            values.append("")
        elif field == "is_reply":
            values.append(str(value).lower())
        else:
            values.append(str(value))
    return tuple(values)


directory = Path(sys.argv[1] if len(sys.argv) > 1 else "output")
top_n = int(sys.argv[2] if len(sys.argv) > 2 else 5)
errors: list[str] = []
loaded: dict[str, list[dict]] = {}
format_counts: dict[str, dict[str, int]] = {}

for stem, key in (("videos", "video_id"), ("comments", "comment_id")):
    json_rows = json.loads((directory / f"{stem}.json").read_text(encoding="utf-8"))
    with (directory / f"{stem}.csv").open(encoding="utf-8-sig", newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    parquet_rows = pq.read_table(directory / f"{stem}.parquet").to_pylist()
    loaded[stem] = json_rows
    format_counts[stem] = {"json": len(json_rows), "csv": len(csv_rows), "parquet": len(parquet_rows)}
    if len(set(format_counts[stem].values())) != 1:
        errors.append(f"{stem}: format count mismatch")
    fields = list(json_rows[0]) if json_rows else []
    json_core = sorted(normalized(row, fields) for row in json_rows)
    if json_core != sorted(normalized(row, fields) for row in csv_rows): errors.append(f"{stem}: CSV field mismatch")
    if json_core != sorted(normalized(row, fields) for row in parquet_rows): errors.append(f"{stem}: Parquet field mismatch")
    ids = [row[key] for row in json_rows]
    if len(ids) != len(set(ids)): errors.append(f"{stem}: duplicate {key}")

videos, comments = loaded["videos"], loaded["comments"]
video_counts = Counter(row["keyword"] for row in videos)
if any(count != top_n for count in video_counts.values()): errors.append(f"top N mismatch: {dict(video_counts)}")
comment_ids = {row["comment_id"] for row in comments}
orphans = [row["comment_id"] for row in comments if row["is_reply"] and row["parent_comment_id"] not in comment_ids]
if orphans: errors.append(f"orphan replies: {orphans}")

checkpoint = json.loads((directory / "checkpoint.json").read_text(encoding="utf-8"))
actual_counts = {"videos": len(videos), "comments": len(comments), "replies": sum(row["is_reply"] for row in comments)}
if checkpoint["counts"] != actual_counts: errors.append(f"checkpoint mismatch: {checkpoint['counts']} != {actual_counts}")

report = {
    "status": "PASS" if not errors else "FAIL",
    "errors": errors,
    "keyword_video_counts": dict(video_counts),
    "format_counts": format_counts,
    "checkpoint_counts": checkpoint["counts"],
    "comment_counts_by_video": dict(Counter(row["video_id"] for row in comments)),
    "reply_counts_by_video": dict(Counter(row["video_id"] for row in comments if row["is_reply"])),
    "sample_video": videos[0] if videos else None,
    "sample_comment": comments[0] if comments else None,
    "sample_reply": next((row for row in comments if row["is_reply"]), None),
}
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if not errors else 1)
