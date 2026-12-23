from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path[:0] = [
    str(ROOT / "mitsake"),
    str(ROOT / "mitsake" / "scripts"),
    str(EXP),
]
import m1273_native_root_error_decomposition as codec
from scrabble_engine.agents import (
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
    equity,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

PREREG = EXP / "M1347_opponent_bingo_exposure_preflight_preregistration.md"
RESULT = EXP / "M1347_opponent_bingo_exposure_preflight.json"
TURN_FILE = EXP / "M1315_panel_rollout_turns.jsonl"
LEXICON = codec.codec.get_cached_lexicon(codec.codec.default_lexicon_path())
WORLD_COUNT = 32
ROOT_SEED = 13470131


def move_id(move) -> str:
    raw = json.dumps(
        [move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)],
        separators=(",", ":"),
    ).encode()
    return hashlib.sha256(raw).hexdigest()


def select_positions():
    first_by_seed = {}
    with TURN_FILE.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row.get("experiment_id") != "M1315_panel_rollout" or row.get("agent_id") != "search":
                continue
            view = row.get("public_view_before") or {}
            if int(view.get("opponent_rack_size", 0)) != 7:
                continue
            bag = int(view.get("bag_count", -1))
            if not 1 <= bag <= 45:
                continue
            seed = int(row["seed"])
            if seed not in first_by_seed:
                first_by_seed[seed] = {
                    "seed_cluster": seed,
                    "game_index": int(row["game_index"]),
                    "turn_index": int(row["turn_index"]),
                    "public_view": view,
                }
    selected = sorted(
        first_by_seed.values(),
        key=lambda item: hashlib.sha256(f"M1347:{item['seed_cluster']}".encode()).digest(),
    )[:20]
    return selected


def after_board(view, move):
    board = view.board.copy()
    for placement in move.placements:
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return board


def has_legal_bingo(board, rack, lexicon) -> bool:
    return any(len(move.placements) == 7 for move in generate_plays(board, list(rack), lexicon))


def analyze(position):
    view = codec.codec.parse_view(position["public_view"], LEXICON)
    seed = ROOT_SEED ^ position["seed_cluster"]
    agent = SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        exact_endgame=True,
        candidate_pool="equity",
    )
    if not agent._rust_rollout_eligible():
        raise RuntimeError("current production native 6x4 route unavailable")
    selected = agent.choose(view)
    legal = generate_plays(view.board, view.rack, view.lexicon)
    support = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    ids = [move_id(move) for move in support]
    selected_id = move_id(selected)
    if selected_id not in ids or len(set(ids)) != 6:
        raise RuntimeError("current selected action is outside exact equity-six support")
    equities = [equity(view.board, view.rack, move, lexicon_name=view.lexicon.name) for move in support]
    selected_idx = ids.index(selected_id)
    racks = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, WORLD_COUNT, seed ^ 0x4D1347,
    )
    risks = [0] * len(support)
    for index, move in enumerate(support):
        board = after_board(view, move)
        for rack in racks:
            risks[index] += int(has_legal_bingo(board, rack, view.lexicon))
    rates = [risk / len(racks) for risk in risks]
    admissible = [
        i for i, value in enumerate(equities)
        if value >= equities[selected_idx] - 5.0
    ]
    alternative_idx = min(admissible, key=lambda i: (rates[i], -equities[i], ids[i]))
    reduction = rates[selected_idx] - rates[alternative_idx]
    return {
        "seed_cluster": position["seed_cluster"],
        "game_index": position["game_index"],
        "turn_index": position["turn_index"],
        "bag_count": view.bag_count,
        "worlds": len(racks),
        "selected_action_sha256": selected_id,
        "alternative_action_sha256": ids[alternative_idx],
        "selected_is_alternative": selected_idx == alternative_idx,
        "selected_equity": equities[selected_idx],
        "alternative_equity": equities[alternative_idx],
        "selected_bingo_worlds": risks[selected_idx],
        "alternative_bingo_worlds": risks[alternative_idx],
        "selected_bingo_rate": rates[selected_idx],
        "alternative_bingo_rate": rates[alternative_idx],
        "risk_reduction": reduction,
    }


def main():
    if not PREREG.is_file() or RESULT.exists():
        raise RuntimeError("preregistration missing or result already exists")
    selected = select_positions()
    if len(selected) != 20:
        raise RuntimeError(f"registered cohort requires 20 roots, found {len(selected)}")
    started = time.perf_counter()
    records = [analyze(position) for position in selected]
    actionable = [
        row for row in records
        if row["selected_bingo_rate"] >= 0.125 and row["risk_reduction"] >= 0.125
    ]
    result = {
        "experiment": "M1347",
        "stage": "outcome_blind_supported_action_opponent_bingo_preflight",
        "strength_inference_permitted": False,
        "protocol_outcomes_read": False,
        "input_trace": "M1315_panel_rollout_turns.jsonl; only search public_view_before read",
        "input_trace_sha256": hashlib.sha256(TURN_FILE.read_bytes()).hexdigest(),
        "selected_roots": len(records),
        "independent_seed_clusters": len({row["seed_cluster"] for row in records}),
        "worlds_per_root": WORLD_COUNT,
        "support_size": 6,
        "current_production_policy": "Rust 6x4 depth1, same deterministic seed per root",
        "actionable_roots": len(actionable),
        "advance_gate_passed": len(actionable) >= 4,
        "mean_selected_bingo_rate": sum(r["selected_bingo_rate"] for r in records) / len(records),
        "mean_best_admissible_bingo_rate": sum(r["alternative_bingo_rate"] for r in records) / len(records),
        "mean_risk_reduction": sum(r["risk_reduction"] for r in records) / len(records),
        "elapsed_seconds": time.perf_counter() - started,
        "records": records,
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    main()
