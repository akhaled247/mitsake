"""Audit candidate-ranking JSONL for size, labels, game grouping, and leakage."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable


FORBIDDEN_FIELDS = {
    "opponent_rack",
    "opponentrack",
    "known_opponent_rack",
    "hidden_rack",
    "rack_contents_opponent",
    "opponent_rack_tiles",
    "bag_order",
    "future_bag_order",
    "future_tiles",
}
TEACHER_VALUE_FIELDS = {
    "teacher_value",
    "teacher_rank",
    "simulation_value",
    "search_value",
    "rollout_mean",
    "win_probability",
}


def _hidden_paths(value: Any, prefix: str = "$") -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).lower().replace("-", "_")
            path = f"{prefix}.{key}"
            if normalized in FORBIDDEN_FIELDS:
                found.append(path)
            found.extend(_hidden_paths(child, path))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(_hidden_paths(child, f"{prefix}[{index}]"))
    return found


def audit_rows(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    row_count = 0
    seed_groups: set[str] = set()
    game_groups: set[tuple[str, str]] = set()
    missing_game_identity = 0
    candidate_rows = 0
    candidate_items = 0
    teacher_rank_rows = 0
    chosen_rows = 0
    reply_rows = 0
    hidden_fields: list[str] = []

    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each JSONL row must be an object")
        row_count += 1
        seed = row.get("seed")
        game_index = row.get("game_index")
        if seed is None:
            missing_game_identity += 1
        else:
            seed_groups.add(str(seed))
            if game_index is None:
                missing_game_identity += 1
            else:
                game_groups.add((str(seed), str(game_index)))

        candidates = row.get("top_candidates")
        if isinstance(candidates, list):
            candidate_rows += 1
            candidate_items += len(candidates)
            if any(
                isinstance(candidate, dict)
                and TEACHER_VALUE_FIELDS.intersection(candidate)
                for candidate in candidates
            ):
                teacher_rank_rows += 1
        if isinstance(row.get("chosen"), dict):
            chosen_rows += 1
        if isinstance(row.get("macondo_reply"), dict):
            reply_rows += 1
        hidden_fields.extend(_hidden_paths(row))

    return {
        "rows": row_count,
        "unique_seeds": len(seed_groups),
        "unique_seed_game_groups": len(game_groups),
        "rows_missing_seed_or_game_index": missing_game_identity,
        "candidate_snapshot_rows": candidate_rows,
        "candidate_snapshot_items": candidate_items,
        "rows_with_teacher_candidate_values": teacher_rank_rows,
        "rows_with_chosen_action": chosen_rows,
        "rows_with_observed_opponent_reply": reply_rows,
        "forbidden_hidden_field_paths": sorted(set(hidden_fields)),
    }


def audit_jsonl(path: Path) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc.msg}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: row must be an object")
            rows.append(value)
    return audit_rows(rows)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    sources = []
    all_hidden: list[str] = []
    for path in args.paths:
        summary = audit_jsonl(path)
        all_hidden.extend(f"{path}:{item}" for item in summary["forbidden_hidden_field_paths"])
        sources.append({
            "path": str(path),
            "sha256": file_sha256(path),
            **summary,
        })
    report = {"schema_version": 1, "sources": sources, "hidden_field_paths": all_hidden}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"sources": len(sources), "hidden_field_paths": len(all_hidden), "output": str(args.output)}))
    return 0 if not all_hidden else 2


if __name__ == "__main__":
    raise SystemExit(main())
