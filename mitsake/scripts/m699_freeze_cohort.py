"""Freeze the lowest-complexity eligible M699 public roots before evaluation."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import get_cached_lexicon  # noqa: E402
from scrabble_engine.m675_exact_search import (  # noqa: E402
    _legal_actions, public_state_to_template, root_observation_key,
    worlds_from_public_state,
)

MINIMUMS = {"development": 6, "heldout": 8}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(MINIMUMS), required=True)
    args = parser.parse_args()
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    implementation_path = exp / "M-699_implementation_freeze.json"
    cohort_path = exp / f"M-699_{args.split}_public_cohort.json"
    out = exp / f"M-699_{args.split}_cohort_freeze.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M699 cohort freeze: {out}")
    implementation = json.loads(implementation_path.read_text(encoding="utf-8"))
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise SystemExit(f"M699 implementation source changed: {item['path']}")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    claimed = cohort.pop("cohort_sha256", None)
    if hashlib.sha256(json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != claimed:
        raise SystemExit("M699 public cohort checksum mismatch")
    cohort["cohort_sha256"] = claimed
    if cohort["split"] != args.split or not cohort["games_complete"]:
        raise SystemExit("M699 cohort split or game-completion gate failed")
    if cohort["seed_frame"] != implementation["seed_frames"][args.split]:
        raise SystemExit("M699 source frame mismatch")
    if cohort["hidden_racks_bag_order_and_outcomes_serialized"] is not False:
        raise SystemExit("collector did not certify public-only serialization")
    lexicon = get_cached_lexicon(implementation["lexicon_path"])
    best_by_seed = {}
    all_candidates = []
    permitted = {"source_seed", "turn_index", "player", "scores", "consecutive_zeros",
                 "board", "rack", "unseen", "opponent_rack_size", "bag_count",
                 "legal_play_count", "public_history"}
    for row in cohort["rows"]:
        if set(row) != permitted:
            raise SystemExit("M699 public cohort row contains unregistered fields")
        template = public_state_to_template(row, lexicon)
        worlds = worlds_from_public_state(template, root_player=row["player"])
        plays = [move for move in _legal_actions(template) if move.kind == "play"]
        if (len(worlds) < 2 or len(plays) < 2 or len(plays) != row["legal_play_count"]
                or len({root_observation_key(world.game, row["player"]) for world in worlds}) != 1):
            raise SystemExit("M699 public root eligibility reconstruction failed")
        item = {
            "source_seed": row["source_seed"], "turn_index": row["turn_index"],
            "public_complexity": len(worlds) * len(plays),
            "hidden_world_count": len(worlds), "legal_root_play_count": len(plays),
            "public_root": row,
        }
        all_candidates.append(item)
        previous = best_by_seed.get(row["source_seed"])
        if previous is None or (item["public_complexity"], item["turn_index"]) < (
            previous["public_complexity"], previous["turn_index"]
        ):
            best_by_seed[row["source_seed"]] = item
    ranked = sorted(best_by_seed.values(), key=lambda item: (
        item["public_complexity"], item["source_seed"], item["turn_index"]
    ))
    required = MINIMUMS[args.split]
    if len(ranked) < required:
        raise SystemExit(f"M699 cohort infeasible: {len(ranked)} < {required} source games")
    result = {
        "experiment": "M699", "split": args.split,
        "status": "FROZEN_PUBLIC_COHORT_BEFORE_SOLVER_VALUES",
        "implementation_freeze_sha256": sha(implementation_path),
        "collection_sha256": sha(cohort_path),
        "ranking_rule": "per game retain lowest public complexity; select ascending complexity, seed, turn",
        "candidate_count": len(all_candidates), "eligible_source_games": len(ranked),
        "ranked_source_roots": ranked, "selected_roots": ranked[:required],
    }
    result["cohort_freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "candidates": len(all_candidates),
                      "eligible_source_games": len(ranked),
                      "selected": [{key: item[key] for key in (
                          "source_seed", "turn_index", "public_complexity",
                          "hidden_world_count", "legal_root_play_count")}
                          for item in result["selected_roots"]]}, indent=2))


if __name__ == "__main__":
    main()
