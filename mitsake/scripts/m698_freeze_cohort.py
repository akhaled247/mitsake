"""Public-only M698 complexity ranking and cohort freeze."""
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


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(MINIMUMS), required=True)
    args = parser.parse_args()
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    base_implementation_path = exp / "M-698_implementation_freeze.json"
    amendment_path = exp / "M-698_implementation_freeze_amendment_01.json"
    implementation_path = amendment_path if amendment_path.exists() else base_implementation_path
    cohort_path = exp / f"M-698_{args.split}_public_cohort.json"
    output_path = exp / f"M-698_{args.split}_cohort_freeze.json"
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite cohort freeze: {output_path}")

    implementation = json.loads(implementation_path.read_text(encoding="utf-8"))
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            raise SystemExit(f"implementation source changed: {item['path']}")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    claimed = cohort.pop("cohort_sha256", None)
    actual = hashlib.sha256(json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if actual != claimed:
        raise SystemExit("public cohort checksum mismatch")
    cohort["cohort_sha256"] = claimed
    if cohort.get("split") != args.split:
        raise SystemExit("cohort split mismatch")
    if cohort.get("seed_frame") != implementation["seed_frames"][args.split]:
        raise SystemExit("cohort seed frame mismatch")
    if cohort.get("hidden_racks_bag_order_and_outcomes_serialized") is not False:
        raise SystemExit("cohort contains a prohibited private-data declaration")
    if not cohort.get("complete"):
        raise SystemExit("source games are incomplete")

    lexicon = get_cached_lexicon(implementation["lexicon_path"])
    best_by_game: dict[int, dict] = {}
    ranked_candidates = []
    for row in cohort["rows"]:
        allowed_row_fields = {
            "source_seed", "turn_index", "player", "scores", "consecutive_zeros",
            "board", "rack", "unseen", "opponent_rack_size", "bag_count",
            "legal_play_count", "public_history",
        }
        if set(row) != allowed_row_fields:
            raise SystemExit("public row schema contains missing or unregistered fields")
        if (not 1 <= int(row["bag_count"]) <= 3 or len(row["rack"]) != 7
                or row["opponent_rack_size"] <= 0):
            raise SystemExit("collector emitted a root outside registered public criteria")
        template = public_state_to_template(row, lexicon)
        worlds = worlds_from_public_state(template, root_player=int(row["player"]))
        if len({root_observation_key(item.game, int(row["player"])) for item in worlds}) != 1:
            raise SystemExit("reconstructed hidden worlds disagree on public root identity")
        plays = [move for move in _legal_actions(template) if move.kind == "play"]
        if len(plays) != int(row["legal_play_count"]) or len(worlds) < 2 or len(plays) < 2:
            raise SystemExit("public eligibility descriptor failed reconstruction")
        descriptor = len(worlds) * len(plays)
        item = {
            "source_seed": int(row["source_seed"]),
            "turn_index": int(row["turn_index"]),
            "public_complexity": descriptor,
            "hidden_world_count": len(worlds),
            "legal_root_play_count": len(plays),
            "public_root": row,
        }
        ranked_candidates.append(item)
        prior = best_by_game.get(item["source_seed"])
        if prior is None or (
            -item["public_complexity"], item["source_seed"], item["turn_index"]
        ) < (
            -prior["public_complexity"], prior["source_seed"], prior["turn_index"]
        ):
            best_by_game[item["source_seed"]] = item

    ranked = sorted(best_by_game.values(), key=lambda item: (
        -item["public_complexity"], item["source_seed"], item["turn_index"]
    ))
    required = MINIMUMS[args.split]
    if len(ranked) < required:
        raise SystemExit(f"cohort infeasible: only {len(ranked)} distinct eligible games")
    selected = ranked[:required]
    result = {
        "experiment": "M698",
        "split": args.split,
        "status": "FROZEN_PUBLIC_COHORT_BEFORE_AGENT_ACTIONS_AND_EXACT_VALUES",
        "implementation_freeze_sha256": _sha(implementation_path),
        "collection_sha256": _sha(cohort_path),
        "ranking_rule": "descending hidden_world_count * legal_root_play_count; then seed, turn",
        "eligible_candidate_count": len(ranked_candidates),
        "eligible_distinct_source_games": len(ranked),
        "ranked_best_root_per_source_game": ranked,
        "selected_roots": selected,
    }
    result["cohort_freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "candidates": len(ranked_candidates),
                      "eligible_games": len(ranked), "selected": [
                          {key: item[key] for key in ("source_seed", "turn_index",
                                                       "public_complexity", "hidden_world_count",
                                                       "legal_root_play_count")}
                          for item in selected]}, indent=2))


if __name__ == "__main__":
    main()
