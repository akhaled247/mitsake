"""Materialize pairwise chosen-action bits from M-299 teacher action IDs."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m299_teacher_data_pilot import validate_decision_record


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def materialize_labels(source: Path, output: Path, manifest: Path) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    source_lines = source.read_text(encoding="utf-8").splitlines()
    for line_number, line in enumerate(source_lines, 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{source}:{line_number}: invalid JSON") from exc
        validate_decision_record(row)
        candidates = row["candidates"]
        action_id = row["teacher_action_id"]
        for candidate in candidates:
            candidate["teacher_chosen"] = candidate["candidate_id"] == action_id
        chosen_count = sum(bool(candidate["teacher_chosen"]) for candidate in candidates)
        expected = int(bool(row["teacher_action_in_pool"]))
        if chosen_count != expected:
            raise ValueError(f"{source}:{line_number}: chosen label count mismatch")
        rows.append(row)

    output.parent.mkdir(parents=True, exist_ok=True)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    candidate_count = sum(len(row["candidates"]) for row in rows)
    chosen_count = sum(
        int(candidate["teacher_chosen"])
        for row in rows
        for candidate in row["candidates"]
    )
    payload = {
        "schema_version": 1,
        "collection_id": "M-299",
        "label": "pairwise teacher-selected action versus unselected candidates",
        "source_path": str(source.resolve()),
        "source_sha256": _sha256(source),
        "output_path": str(output.resolve()),
        "output_sha256": _sha256(output),
        "decision_rows": len(rows),
        "candidate_rows": candidate_count,
        "positive_action_labels": chosen_count,
        "all_groups_are_collection_only": True,
        "split_unit": "complete (seed, game_index)",
        "validation_or_test_eligible": False,
        "training_split_eligible_after_combining_with_fresh_groups": True,
        "validation_or_test_eligible": False,
        "model_selection_eligible": False,
    }
    manifest.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    result = materialize_labels(args.source, args.output, args.manifest)
    print(json.dumps({key: result[key] for key in (
        "decision_rows",
        "candidate_rows",
        "positive_action_labels",
        "validation_or_test_eligible",
        "training_split_eligible_after_combining_with_fresh_groups",
    )}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
