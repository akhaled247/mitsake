"""Open sealed M727 rack labels only after label-blind actions are frozen."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.m727_decision_value import (
    RootSelections,
    move_from_payload,
    score_root_labels,
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--prediction-freeze", type=Path, required=True)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--sealed-racks", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    if args.results.exists():
        raise FileExistsError("M727 result artifact already exists")
    freeze = json.loads(args.prediction_freeze.read_text(encoding="utf-8"))
    frozen_hash = freeze.pop("freeze_sha256", None)
    actual_hash = hashlib.sha256(
        json.dumps(freeze, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if (freeze.get("status") != "PREDICTIONS_FROZEN_PRE_LABELS"
            or frozen_hash != actual_hash
            or freeze.get("predictions_sha256") != sha256(args.predictions)
            or freeze.get("public_roots_sha256") != sha256(args.roots)):
        raise RuntimeError("M727 label-blind prediction freeze/hash verification failed")

    predictions = read_jsonl(args.predictions)
    roots = read_jsonl(args.roots)
    root_by_key = {tuple(row["root_key"]): row for row in roots}
    if len(root_by_key) != len(roots):
        raise ValueError("duplicate public root key")
    # The sealed stream is opened only after the prediction file is authenticated.
    sealed_rows = read_jsonl(args.sealed_racks)
    sealed = {tuple(row["root_key"]): str(row["rack"]) for row in sealed_rows}
    if len(sealed) != len(sealed_rows):
        raise ValueError("duplicate sealed rack key")

    lexicon = get_cached_lexicon(args.lexicon)
    scored = []
    missing = []
    for row in predictions:
        key = tuple(int(value) for value in row["root_key"])
        root = root_by_key.get(key)
        rack_text = sealed.get(key)
        if root is None or rack_text is None:
            missing.append(list(key))
            continue
        view = deserialize_view(root["current_view"], lexicon)
        actual_rack = tuple(rack_text)
        if len(actual_rack) != view.opponent_rack_size:
            raise ValueError(f"actual rack size mismatch for root {key}")
        actual_counts = Counter(actual_rack)
        if any(actual_counts[token] > view.unseen[token] for token in actual_counts):
            raise ValueError(f"actual rack is incompatible with public unseen tiles at {key}")
        actions = tuple(move_from_payload(payload) for payload in row["candidate_actions"])
        selections = RootSelections(
            actions=actions,
            uniform=move_from_payload(row["uniform_action"]),
            posterior=move_from_payload(row["posterior_action"]),
            uniform_discovery_value=float(row["uniform_discovery_value"]),
            posterior_discovery_value=float(row["posterior_discovery_value"]),
            discovery_calls=int(row["selection_calls_both_arms"]),
        )
        scored_row = score_root_labels(
            view, selections, actual_rack, seed=int(row["selection_seed"])
        )
        scored_row.update({"root_key": list(key), "profile": row["profile"]})
        scored.append(scored_row)
    if missing:
        raise ValueError(f"sealed-rack or public-root support missing for {len(missing)} predictions")
    result = {
        "experiment": "M727",
        "status": "SCORED_LABELS_OPENED_POST_FREEZE",
        "prediction_freeze_sha256": frozen_hash,
        "sealed_racks_sha256": sha256(args.sealed_racks),
        "result_rows": len(scored),
        "scored_roots": scored,
        "integrity": {
            "all_predictions_joined": len(scored) == len(predictions),
            "all_racks_physical": True,
            "unequal_call_roots": 0,
        },
    }
    args.results.parent.mkdir(parents=True, exist_ok=True)
    args.results.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
