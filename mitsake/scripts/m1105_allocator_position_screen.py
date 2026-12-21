"""Seedless M1104 early-game clock allocation and decision-value screen."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import scrabble_native

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SAMPLE = EXP / "M1105_frozen_early_views.json"
PREREG = EXP / "M1105_allocator_position_preregistration.md"
OUTPUT = EXP / "M1105_allocator_position_results.json"
PROGRESS = EXP / "M1105_allocator_position_progress.jsonl"
DISCOVERY_SEED = 11040001
EVAL_WORLDS = 64

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.ambiguity_clock import AmbiguityClockAllocator
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_exchanges, generate_plays, notation, pass_move
from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
from scrabble_engine.search_sampling import sample_opponent_rack
from scrabble_engine.tiles import LETTERS
from m1095_m1094_loss_reference import as_public_view, points


def _make_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        rollout_depth_ms_cap=1200.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reject_score_sacrifice_override=True,
    )


def _m1094_prior_views(row: dict) -> list[dict]:
    path = EXP / row["trace"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != row["trace_sha256"]:
        raise RuntimeError(f"M1094 trace hash changed: {path.name}")
    result = []
    for line in path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("event") == "decision_start" and event.get("engine") == "Mitsake":
            result.append(event["view"])
    if len(result) < int(row["own_index"]):
        raise RuntimeError("M1094 target decision index exceeds trace")
    return result[: int(row["own_index"])]


def _m1099_views(row: dict, cache: dict) -> list[dict]:
    key = (int(row["seed"]), int(row["game_index"]))
    if key not in cache:
        path = EXP / "M1099_turn_progress.jsonl"
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["turn_progress_sha256"]:
            raise RuntimeError("M1099 public decision archive hash changed")
        events = [json.loads(line) for line in raw.splitlines()]
        cache[key] = [
            event["public_view_before"] for event in events
            if event.get("event_type") == "completed_decision"
            and event.get("arm") == "champion"
            and (int(event.get("seed", -1)), int(event.get("game_index", -1))) == key
            and int(event.get("player", -1)) == int(event.get("search_seat", -2))
        ]
    if len(cache[key]) < int(row["own_index"]):
        raise RuntimeError("M1099 target decision index exceeds trace")
    return cache[key][: int(row["own_index"])]


def _key(move: Move) -> tuple:
    return move.placement_key()


def _is_legal(move: Move, view: PublicView, legal: list[Move]) -> bool:
    if move.kind == "play":
        return _key(move) in {_key(candidate) for candidate in legal}
    if move.kind == "exchange":
        return _key(move) in {_key(candidate) for candidate in generate_exchanges(view.rack, view.bag_count)}
    return move.kind == "pass" and not legal and not generate_exchanges(view.rack, view.bag_count)


def _root_key(move: Move) -> list[tuple[int, int, int, bool]]:
    return [(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]


def _evaluate_pair(view: PublicView, first: Move, second: Move, position_index: int) -> dict:
    if first.kind != "play" or second.kind != "play":
        return {"evaluated": False, "reason": "continuation diagnostic supports played roots only"}
    rng = random.Random(DISCOVERY_SEED + position_index)
    worlds = [sample_opponent_rack(view.unseen, view.opponent_rack_size, rng)
              for _ in range(EVAL_WORLDS)]
    _ensure_trie(view.lexicon)
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    matrix = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board), _rack_counts(view.rack), unseen,
        [[tile.token() for tile in rack] for rack in worlds],
        [_root_key(first), _root_key(second)],
        [random.Random(DISCOVERY_SEED + position_index * 1000 + i).getstate()
         for i in range(EVAL_WORLDS)],
        True,
    )
    lead = float(view.scores[0] - view.scores[1])
    margins = [[lead + float(value) for value in values] for values in matrix]
    delta = [points(margins[1][i]) - points(margins[0][i]) for i in range(EVAL_WORLDS)]
    spread = [margins[1][i] - margins[0][i] for i in range(EVAL_WORLDS)]
    return {
        "evaluated": True, "worlds": EVAL_WORLDS,
        "heldout_wdl_points_treatment_minus_baseline": statistics.fmean(delta),
        "heldout_wdl_points_ci95": [float(x) for x in np.quantile(delta, [0.025, 0.975])],
        "heldout_spread_treatment_minus_baseline": statistics.fmean(spread),
        "heldout_spread_ci95": [float(x) for x in np.quantile(spread, [0.025, 0.975])],
    }


def main() -> None:
    if OUTPUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1104 screen artifacts")
    if not PREREG.exists():
        raise RuntimeError("M1104 prospective screen specification is required")
    frozen = json.loads(SAMPLE.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(default_lexicon_path())
    cache: dict = {}
    records = []
    with PROGRESS.open("x", encoding="utf-8") as progress:
        for index, row in enumerate(frozen["selected"]):
            view = as_public_view(row["view"], lexicon)
            legal = generate_plays(view.board, view.rack, view.lexicon)
            prior = _m1094_prior_views(row) if row["source"] == "M1094_Quackle" else _m1099_views(row, cache)
            base_agent = _make_agent(8000 + index)
            baseline_warm_ms = 0.0
            for prior_raw in prior[:-1]:
                prior_view = as_public_view(prior_raw, lexicon)
                warm_started = time.perf_counter()
                base_agent.choose(prior_view)
                baseline_warm_ms += (time.perf_counter() - warm_started) * 1000.0
            started = time.perf_counter()
            baseline = base_agent.choose(view)
            baseline_ms = (time.perf_counter() - started) * 1000.0
            baseline_action = notation(view.board, baseline)

            treatment_agent = _make_agent(8000 + index)
            allocator = AmbiguityClockAllocator(treatment_agent, max_trials=128, trial_rate_per_second=40.0)
            warm_records = []
            for prior_raw in prior[:-1]:
                prior_view = as_public_view(prior_raw, lexicon)
                prior_move = allocator.choose(prior_view)
                prior_legal = generate_plays(prior_view.board, prior_view.rack, prior_view.lexicon)
                if not _is_legal(prior_move, prior_view, prior_legal):
                    raise RuntimeError("allocator warm-up emitted an illegal move")
                warm_records.append(allocator.records[-1])
            treatment = allocator.choose(view)
            treatment_ms = allocator.records[-1]["actual_wall_ms"]
            baseline_legal = _is_legal(baseline, view, legal)
            treatment_legal = _is_legal(treatment, view, legal)
            if not baseline_legal or not treatment_legal:
                raise RuntimeError(f"illegal root at frozen view {index}")
            value = _evaluate_pair(view, baseline, treatment, index)
            rec = {
                "source": row["source"], "outcome_stratum": row["result"],
                "seed_cluster": row["seed"], "game_index": row["game_index"],
                "own_decision_index": row["own_index"], "bag_count": view.bag_count,
                "legal_root_count": len(legal), "baseline_action": baseline_action,
                "treatment_action": notation(view.board, treatment),
                "baseline_legal": baseline_legal, "treatment_legal": treatment_legal,
                "baseline_wall_ms": baseline_ms,
                "baseline_warmup_wall_ms": baseline_warm_ms,
                "warmup_decisions": len(warm_records), "warmup_actual_wall_ms": sum(r["actual_wall_ms"] for r in warm_records),
                "warmup_assigned_caps_ms": [r["assigned_cap_ms"] for r in warm_records],
                "target_allocator": allocator.records[-1],
                "game_bank_spent_ms": allocator.spent_ms,
                "game_bank_remaining_ms": allocator.remaining_ms,
                "game_bank_overrun_ms": allocator.overrun_ms,
                "independent_continuation": value,
            }
            records.append(rec)
            progress.write(json.dumps(rec, separators=(",", ":")) + "\n")
            progress.flush()
            print(json.dumps({"position": index + 1, "of": len(frozen["selected"]),
                              "source": row["source"], "result": row["result"],
                              "assigned_cap_ms": round(rec["target_allocator"]["assigned_cap_ms"], 1),
                              "trials": rec["target_allocator"]["assigned_trials"],
                              "wall_ms": round(treatment_ms, 1), "fallback": rec["target_allocator"]["fallback_used"],
                              "value_delta": value.get("heldout_wdl_points_treatment_minus_baseline")}), flush=True)
    summary = {
        "experiment": "M1105", "status": "COMPLETE_SEEDLESS_ALLOCATOR_SCREEN",
        "preregistration_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(),
        "frozen_views_sha256": hashlib.sha256(SAMPLE.read_bytes()).hexdigest(),
        "positions": records, "no_game_seeds": True,
        "interpretation_limit": "Public-view two-ply continuation estimates are shallow diagnostic value, not game outcomes or strength evidence.",
    }
    OUTPUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("WROTE", OUTPUT, flush=True)


if __name__ == "__main__":
    main()
