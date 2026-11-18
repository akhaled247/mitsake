"""Freeze public M690 roots and native top-four support before any outcome values."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FILES = {
    "development": (EXP / "M-690_development_positions.json",
                    EXP / "M-690_development_cohort_freeze.json"),
    "heldout": (EXP / "M-690_heldout_positions.json",
                EXP / "M-690_heldout_cohort_freeze.json"),
}


def _digest(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def freeze(split: str) -> dict:
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m688_public_search import _public_template
    from scrabble_engine.m690_rollout import top_four_public_actions
    from scrabble_engine.moves import generate_plays
    from scripts.m690_collect_positions import _root_hash

    if split not in FILES:
        raise ValueError("split must be development or heldout")
    source_path, out = FILES[split]
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M690 cohort freeze: {out}")
    source = json.loads(source_path.read_text(encoding="utf-8"))
    source_hash = source.get("collection_sha256")
    check = dict(source)
    check.pop("collection_sha256", None)
    if source_hash != _digest(check) or source.get("split") != split or not source.get("complete"):
        raise RuntimeError("M690 source collection failed label-blind integrity checks")
    if len(source.get("rows", [])) != 12 or source.get("phase_counts") != {
            "opening": 4, "midgame": 4, "low_bag": 4}:
        raise RuntimeError("M690 source cohort does not meet frozen phase quotas")

    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    for row in source["rows"]:
        if _root_hash(row) != row.get("root_sha256"):
            raise RuntimeError("M690 source root hash mismatch")
        game = _public_template(row, lexicon)
        native = top_four_public_actions(game)
        legal = {move.placement_key() for move in generate_plays(
            game.board, game.racks[game.turn], lexicon
        )}
        if len(native) != 4 or any(move.placement_key() not in legal for move in native):
            raise RuntimeError("M690 native top-four support is incomplete or illegal")
        action_keys = [
            [[int(r), int(c), str(letter), bool(blank)]
             for r, c, letter, blank in move.placement_key()]
            for move in native
        ]
        rows.append({
            "public_root": row,
            "ordered_action_placement_keys": action_keys,
            "action_support_sha256": _digest({"actions": action_keys}),
        })
    payload = {
        "experiment": "M690", "split": split,
        "source_collection_sha256": source_hash,
        "phase_counts": source["phase_counts"],
        "root_count": len(rows), "roots": rows,
        "supports_frozen_before_any_outcome_values": True,
        "hidden_rack_or_bag_order_serialized": False,
        "outcomes_computed": False,
    }
    payload["cohort_freeze_sha256"] = _digest(payload)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "roots"}, indent=2))
    return payload


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python scripts/m690_freeze_cohort.py development|heldout")
    freeze(sys.argv[1])
