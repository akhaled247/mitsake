"""Post-hoc common-world evaluator check for M907's identical-state decisions.

This is descriptive diagnosis only. It does not modify the preregistered M907
analysis or provide a promotion result.
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-907"
OUTPUT = EXPERIMENT / "holdout_diagnosis.json"
WORLDS = 256
ARMS = ("uniform_fixed12_400ms", "paired_halving_400ms")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m310_candidate_audit import (  # noqa: E402
    _board,
    _placements_key,
    _public_unseen,
    _rack,
)
from scripts.m377_paired_sequential_move_identification import _draw_world, _value  # noqa: E402
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import Move, generate_plays  # noqa: E402
from scrabble_engine.rules import Placement  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def state_key(row: dict) -> tuple:
    return (
        int(row["seed"]), int(row["game_index"]), int(row["player"]),
        tuple(row["board_before"]), row["acting_rack_before"],
        tuple(int(value) for value in row["scores_before"]),
        int(row["bag_count_before"]),
    )


def seed_for(key: tuple) -> int:
    payload = json.dumps(key, separators=(",", ":")).encode("utf-8")
    return int.from_bytes(hashlib.sha256(b"M907-posthoc-common-holdout:" + payload).digest()[:8], "little")


def main() -> None:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    reservation = json.loads((EXPERIMENT.parent / "M-907_seed_reservation.json").read_text())
    if reservation["status"] != "COMPLETE_ANALYZED" or reservation["valid_clusters"] != 12:
        raise ValueError("M907 primary analysis must be complete before this descriptive follow-up")

    grouped: dict[str, dict[tuple, dict]] = {arm: {} for arm in ARMS}
    input_paths: list[Path] = []
    for seed in range(20297600, 20297612):
        for arm in ARMS:
            path = EXPERIMENT / "data" / str(seed) / arm / "turns.jsonl"
            input_paths.append(path)
            with path.open(encoding="utf-8") as stream:
                for line in stream:
                    row = json.loads(line)
                    if row.get("agent_id") == "search":
                        key = state_key(row)
                        if key in grouped[arm]:
                            raise ValueError(f"duplicate matched-state signature in {arm}: {key[:3]}")
                        grouped[arm][key] = row

    common = sorted(set(grouped[ARMS[0]]) & set(grouped[ARMS[1]]), key=repr)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    observations = []
    started = time.perf_counter()
    for index, key in enumerate(common, 1):
        rows = {arm: grouped[arm][key] for arm in ARMS}
        if any(row["move_kind"] != "play" for row in rows.values()):
            raise ValueError("matched-state cohort unexpectedly contains a non-play decision")
        base = rows[ARMS[0]]
        context_row = dict(base)
        context_row["consecutive_zeros_before"] = int(
            base["public_view_before"]["consecutive_zeros"]
        )
        board = _board(context_row["board_before"])
        rack = _rack(context_row["acting_rack_before"])
        player = int(context_row["player"])
        opponent_size = int(context_row["rack_sizes_before"][1 - player])
        unseen_counter = _public_unseen(context_row["board_before"], rack)
        unseen = [token for token, count in sorted(unseen_counter.items()) for _ in range(count)]
        view = PublicView(
            board=board, rack=rack, unseen=unseen_counter,
            opponent_rack_size=opponent_size,
            bag_count=int(context_row["bag_count_before"]),
            scores=tuple(int(value) for value in context_row["scores_before"]),
            player=player, lexicon=lexicon, endgame_mode="wespa_double",
            consecutive_zeros=int(context_row["consecutive_zeros_before"]),
        )
        selected_moves = {}
        for arm, row in rows.items():
            action = row["move_before"]
            placements = tuple(Placement(
                row=int(item["row"]), col=int(item["col"]),
                letter=str(item["letter"]), is_blank=bool(item["is_blank"]),
            ) for item in action["placements"])
            move = Move(
                kind="play", placements=placements, score=int(action["score"]),
                words=tuple(action["words"]),
            )
            legal_keys = {_placements_key(candidate) for candidate in generate_plays(board, rack, lexicon)}
            if _placements_key(move) not in legal_keys:
                raise ValueError(f"recorded chosen move is not legal under frozen NWL23: {key[:3]} {arm}")
            if row["search_decision_diagnostics"]["selected_notation"] != row["move_notation"]:
                raise ValueError(f"selected notation disagrees with applied move: {key[:3]} {arm}")
            selected_moves[arm] = move

        stream_seed = seed_for(key)
        rng = random.Random(stream_seed)
        paired_differences = []
        values_by_arm = {arm: [] for arm in ARMS}
        for world_index in range(WORLDS):
            world = _draw_world(rng, unseen, opponent_size)
            world_seed = (stream_seed + world_index) & ((1 << 64) - 1)
            values = {
                arm: _value(view, selected_moves[arm], world, world_seed)
                for arm in ARMS
            }
            for arm in ARMS:
                values_by_arm[arm].append(values[arm])
            paired_differences.append(values[ARMS[1]] - values[ARMS[0]])
        mean_difference = statistics.fmean(paired_differences)
        observations.append({
            "state": {
                "seed": key[0], "game_index": key[1], "player": key[2],
                "turn_index": {arm: rows[arm]["turn_index"] for arm in ARMS},
                "rack": key[4], "scores": list(key[5]), "bag_count": key[6],
                "board": list(key[3]),
            },
            "moves": {arm: rows[arm]["move_notation"] for arm in ARMS},
            "search_estimates": {
                arm: next(candidate for candidate in rows[arm]["search_decision_diagnostics"]["candidates"]
                          if candidate["candidate_index"] == rows[arm]["search_decision_diagnostics"]["selected_index"])
                for arm in ARMS
            },
            "holdout_worlds": WORLDS,
            "holdout_mean_utility": {
                arm: statistics.fmean(values_by_arm[arm]) for arm in ARMS
            },
            "paired_halving_minus_uniform_mean_utility": mean_difference,
            "paired_world_sd": statistics.stdev(paired_differences),
        })
        if index % 5 == 0 or index == len(common):
            print(f"processed {index}/{len(common)} exact states ({time.perf_counter() - started:.1f}s)", flush=True)

    differences = [row["paired_halving_minus_uniform_mean_utility"] for row in observations]
    report = {
        "experiment_id": "M-907-posthoc-common-holdout-diagnosis",
        "status": "DESCRIPTIVE_ONLY",
        "analysis_type": "post-hoc common-world fixed-evaluator comparison of selected moves on identical states",
        "primary_M907_analysis_sha256": sha256(EXPERIMENT / "analysis.json"),
        "method_source": str((ROOT / "scripts" / "m377_paired_sequential_move_identification.py").relative_to(REPO)),
        "method_source_sha256": sha256(ROOT / "scripts" / "m377_paired_sequential_move_identification.py"),
        "script_sha256": sha256(Path(__file__)),
        "worlds_per_state": WORLDS,
        "matched_state_count": len(common),
        "different_move_count": sum(observations[i]["moves"][ARMS[0]] != observations[i]["moves"][ARMS[1]] for i in range(len(observations))),
        "paired_halving_minus_uniform_mean_holdout_utility": statistics.fmean(differences) if differences else None,
        "states_paired_halving_higher": sum(value > 0 for value in differences),
        "states_tied": sum(value == 0 for value in differences),
        "states_uniform_higher": sum(value < 0 for value in differences),
        "raw_input_sha256": {str(path.relative_to(EXPERIMENT)): sha256(path) for path in input_paths},
        "states": observations,
        "limitations": [
            "The common states are selected post hoc from the same M907 games and are not an independent cohort.",
            "The fixed depth-2 holdout evaluator is not game outcome ground truth.",
            "These descriptive results do not authorize strength promotion or a default change.",
        ],
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "matched_state_count", "different_move_count",
        "paired_halving_minus_uniform_mean_holdout_utility",
        "states_paired_halving_higher", "states_tied", "states_uniform_higher",
    )}, indent=2))


if __name__ == "__main__":
    main()
