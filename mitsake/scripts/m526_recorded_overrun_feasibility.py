"""Replay one recorded hard turn and probe the 3s deadline reserve."""

from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in os.sys.path:
    os.sys.path.insert(0, str(ROOT))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, notation
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import rack_token


EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = EXPERIMENTS / "M-524_control.jsonl"
OUTPUT = EXPERIMENTS / "M-526_recorded_overrun_feasibility.json"
RESULTS = EXPERIMENTS / "M-526_recorded_overrun_feasibility_results.md"
SOURCE_SEED = 20_269_665
GAME_INDEX = 17
TARGET_TURN = 11
DEADLINE_MS = 3000.0
ROLLOUT_CAP_MS = 3000.0
RESERVES_MS = (0.0, 750.0)
REPETITIONS = 4


def board_rows(game: Game) -> list[str]:
    return [
        "".join(
            "." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
            for tile in row
        )
        for row in game.board.grid
    ]


def replay_target():
    records = []
    for line in TRACE.open(encoding="utf-8"):
        row = json.loads(line)
        if row.get("seed") == SOURCE_SEED and row.get("game_index") == GAME_INDEX:
            records.append(row)
    records.sort(key=lambda row: row["turn_index"])
    if len(records) <= TARGET_TURN:
        raise RuntimeError(f"trace has only {len(records)} turns")

    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=SOURCE_SEED)
    for record in records[:TARGET_TURN]:
        if record["move_kind"] != "play":
            raise RuntimeError("the frozen replay prefix contains a non-play action")
        if board_rows(game) != record["board_before"]:
            raise RuntimeError(f"board mismatch before turn {record['turn_index']}")
        placements = []
        for r, (before, after) in enumerate(zip(record["board_before"], record["board_after"])):
            for c, (old, new) in enumerate(zip(before, after)):
                if old == "." and new != ".":
                    placements.append(Placement(r, c, new.upper(), new.islower()))
                elif old != new:
                    raise RuntimeError(f"unexpected board mutation at turn {record['turn_index']}")
        if not placements:
            raise RuntimeError(f"no placements recovered at turn {record['turn_index']}")
        game.apply(Move(kind="play", placements=tuple(placements)))
        if board_rows(game) != record["board_after"]:
            raise RuntimeError(f"board mismatch after turn {record['turn_index']}")
        if game.scores != record["scores_after"]:
            raise RuntimeError(f"score mismatch after turn {record['turn_index']}")

    target = records[TARGET_TURN]
    if board_rows(game) != target["board_before"]:
        raise RuntimeError("target board did not reproduce")
    if game.turn != target["player"]:
        raise RuntimeError(f"target player mismatch: replay={game.turn}, trace={target['player']}")
    if game.scores != target["scores_before"]:
        raise RuntimeError(f"target scores mismatch: replay={game.scores}, trace={target['scores_before']}")
    if len(game.bag) != target["bag_count_before"]:
        raise RuntimeError(f"target bag mismatch: replay={len(game.bag)}, trace={target['bag_count_before']}")
    rack = "".join(sorted(rack_token(game.racks[game.turn])))
    if rack != target["acting_rack_before"]:
        raise RuntimeError(f"target rack mismatch: replay={rack}, trace={target['acting_rack_before']}")
    return game.public_view(), target


def make_agent(seed: int, reserve_ms: float) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=12, trials=8, reply_eval="max_score",
        rollout_utility="legacy", rollout_depth=2,
        rollout_depth_ms_cap=ROLLOUT_CAP_MS,
        exact_endgame_tile_threshold=6,
        exact_endgame_keep_completed_action=True,
        exact_endgame_root_order=0,
        reject_score_sacrifice_override=True,
        candidate_pool="equity_score_union",
        total_decision_deadline_ms=DEADLINE_MS,
        search_decision_deadline_reserve_ms=reserve_ms,
    )


def run() -> dict:
    view, target = replay_target()
    warm_start = time.perf_counter()
    _ensure_trie(view.lexicon)
    warmup_ms = (time.perf_counter() - warm_start) * 1000
    rows = []
    for repetition in range(REPETITIONS):
        arms = list(RESERVES_MS)
        if repetition % 2:
            arms.reverse()
        for reserve in arms:
            agent = make_agent(SOURCE_SEED + 991 + repetition, reserve)
            started = time.perf_counter()
            move = agent.choose(view)
            elapsed = (time.perf_counter() - started) * 1000
            stats = agent.last_stats
            rows.append({
                "repetition": repetition, "reserve_ms": reserve,
                "elapsed_ms": elapsed,
                "deadline_overrun_ms": stats.decision_deadline_overrun_ms if stats else None,
                "native_search_call_ms": stats.native_search_call_ms if stats else None,
                "depth2_cap_hit": stats.depth2_cap_hit if stats else None,
                "depth2_trials_full": stats.depth2_trials_full if stats else None,
                "move": notation(view.board, move),
            })
    arms_result = {}
    for reserve in RESERVES_MS:
        subset = [row for row in rows if row["reserve_ms"] == reserve]
        times = [row["elapsed_ms"] for row in subset]
        arms_result[str(int(reserve))] = {
            "decisions": len(subset),
            "overruns": sum(float(row["deadline_overrun_ms"] or 0) > 0 for row in subset),
            "median_ms": statistics.median(times),
            "max_ms": max(times),
        }
    status = (
        "RESERVE_FEASIBLE_ON_FIXTURE"
        if arms_result["0"]["overruns"] >= 2 and arms_result["750"]["overruns"] == 0
        and arms_result["750"]["max_ms"] <= DEADLINE_MS
        else "FIXTURE_GATE_NOT_MET"
    )
    result = {
        "experiment_id": "M-526", "status": status,
        "source_experiment": "M-524", "source_seed": SOURCE_SEED,
        "game_index": GAME_INDEX, "turn_index": TARGET_TURN,
        "source_elapsed_ms": target["decision_elapsed_ms"],
        "source_native_search_ms": 1312.5174001324922,
        "target_rack": target["acting_rack_before"],
        "target_bag_count": target["bag_count_before"],
        "target_scores": target["scores_before"],
        "replay_prefix_legal_and_verified": True,
        "warmup_ms_excluded": warmup_ms,
        "deadline_ms": DEADLINE_MS, "rollout_cap_ms": ROLLOUT_CAP_MS,
        "repetitions_per_arm": REPETITIONS, "arms": arms_result, "rows": rows,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M526 recorded-overrun 3s reserve diagnostic\n\n"
        f"**Status:** `{status}`. One reconstructed fixed state; no strength inference.\n\n"
        f"- Replay prefix through turn {TARGET_TURN} verified against trace board, scores, rack, and bag.\n"
        f"- Source decision: {target['decision_elapsed_ms']:.1f}ms at the M524 1.2s cap.\n"
        f"- Reserve 0ms: {arms_result['0']['overruns']}/4 overruns; median/max "
        f"{arms_result['0']['median_ms']:.1f}/{arms_result['0']['max_ms']:.1f}ms.\n"
        f"- Reserve 750ms: {arms_result['750']['overruns']}/4 overruns; median/max "
        f"{arms_result['750']['median_ms']:.1f}/{arms_result['750']['max_ms']:.1f}ms.\n"
        f"- Warmup excluded: {warmup_ms:.1f}ms.\n\n"
        "Fixture is development-only and derived from a retired strength-panel block. "
        "Results do not authorize a strength panel. Raw decisions are in `M-526_recorded_overrun_feasibility.json`.\n",
        encoding="utf-8",
    )
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
