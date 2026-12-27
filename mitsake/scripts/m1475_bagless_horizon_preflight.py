"""M1475 outcome-blind preflight: bagless-horizon endgame vs champion court."""
from __future__ import annotations

import copy
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1475_development_preflight.json"
WARMUP_SEED = 914795100
SEED_START = 914795101
SEED_LIMIT = 914795200
TARGET_STATES = 60
MIN_CHANGED = 15


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                     for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def make_agent(seed: int, *, candidate: bool) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
        bagless_horizon_endgame=candidate,
        bagless_horizon_workers=1,
    )


def capture_states(lex, gt: GreedyAgent) -> tuple[list[dict], int]:
    captured: list[dict] = []
    games = 0
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(captured) >= TARGET_STATES:
            break
        games += 1
        game = Game.new(lex, seed=seed)
        for turn_index in range(200):
            if game.over:
                break
            total = len(game.racks[0]) + len(game.racks[1])
            if len(game.bag) == 0 and 6 < total <= 14:
                view = game.public_view(game.turn)
                if sum(view.unseen.values()) != view.opponent_rack_size:
                    raise RuntimeError(
                        f"bagless public unseen mismatch at local seed {seed}"
                    )
                captured.append({
                    "seed": seed,
                    "turn_index": turn_index,
                    "total_rack_tiles": total,
                    "state": copy.deepcopy(game.to_dict()),
                })
                break
            game.apply(gt.choose(game.public_view()))
            game.assert_tile_invariant()
    return captured, games


def warmup(lex, gt: GreedyAgent) -> dict:
    game = Game.new(lex, seed=WARMUP_SEED)
    for _ in range(3):
        if game.over:
            break
        game.apply(gt.choose(game.public_view()))
    view = game.public_view(game.turn)
    out = {}
    for candidate in (False, True):
        agent = make_agent(game.seed if hasattr(game, "seed") else WARMUP_SEED,
                           candidate=candidate)
        move = agent.choose(view)
        witness = Game.from_dict(copy.deepcopy(game.to_dict()), lex)
        witness.apply(move)
        witness.assert_tile_invariant()
        out["candidate" if candidate else "control"] = {
            "legal": True,
            "kind": move.kind,
            "wall_ms": round(float(
                (agent.last_stats.full_decision_wall_ms
                 if agent.last_stats and agent.last_stats.full_decision_wall_ms
                 else 0.0)
            ), 3),
        }
    return out


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    gt = GreedyAgent()
    warm = warmup(lex, gt)
    states, games_played = capture_states(lex, gt)
    rows = []
    control_times, candidate_times = [], []
    depths: list[int] = []
    fallbacks = 0
    over_2000 = over_2050 = over_2100 = 0
    max_overrun = 0.0
    all_legal = True
    changed = 0
    for index, item in enumerate(states):
        state = item["state"]
        seed = int(item["seed"])
        game = Game.from_dict(copy.deepcopy(state), lex)
        view = game.public_view(game.turn)
        arms = ("control", "candidate") if index % 2 == 0 else ("candidate", "control")
        row = {
            "seed": seed,
            "turn_index": item["turn_index"],
            "total_rack_tiles": item["total_rack_tiles"],
        }
        keys = {}
        for arm in arms:
            agent = make_agent(seed, candidate=(arm == "candidate"))
            t0 = time.perf_counter()
            move = agent.choose(view)
            wall_ms = (time.perf_counter() - t0) * 1000.0
            witness = Game.from_dict(copy.deepcopy(state), lex)
            witness.apply(move)
            witness.assert_tile_invariant()
            keys[arm] = move_key(move)
            st = agent.last_stats
            row[f"{arm}_wall_ms"] = round(wall_ms, 3)
            row["legal"] = True
            if arm == "candidate":
                candidate_times.append(wall_ms)
                over_2000 += int(wall_ms > 2000.0)
                over_2050 += int(wall_ms > 2050.0)
                over_2100 += int(wall_ms > 2100.0)
                depth = int(st.bagless_horizon_completed_depth) if st else 0
                fb = bool(st.bagless_horizon_fallback) if st else True
                ov = float(st.decision_deadline_overrun_ms) if st else 0.0
                depths.append(depth)
                fallbacks += int(fb)
                max_overrun = max(max_overrun, ov)
                row.update({
                    "candidate_depth": depth,
                    "candidate_fallback": fb,
                    "candidate_overrun_ms": round(ov, 3),
                    "candidate_calls": int(st.bagless_horizon_calls) if st else 0,
                })
            else:
                control_times.append(wall_ms)
        changed_i = keys["control"] != keys["candidate"]
        row["changed"] = changed_i
        changed += int(changed_i)
        rows.append(row)

    def summary(values: list[float]) -> dict:
        if not values:
            return {"n": 0}
        ordered = sorted(values)
        return {
            "n": len(values),
            "mean": round(statistics.fmean(values), 3),
            "p50": round(ordered[int(0.50 * (len(ordered) - 1))], 3),
            "p95": round(ordered[int(0.95 * (len(ordered) - 1))], 3),
            "max": round(max(values), 3),
        }

    result = {
        "experiment": "M1475",
        "stage": "outcome_blind_development_preflight",
        "local_seed_range": [SEED_START, SEED_LIMIT],
        "warmup_seed": WARMUP_SEED,
        "games_played": games_played,
        "states_captured": len(states),
        "changed_eligible_states": changed,
        "changed_fraction": round(changed / len(states), 4) if states else 0.0,
        "control_ms": summary(control_times),
        "candidate_ms": summary(candidate_times),
        "candidate_over_2000": over_2000,
        "candidate_over_2050": over_2050,
        "candidate_over_2100": over_2100,
        "max_deadline_overrun_ms": round(max_overrun, 3),
        "completed_depth_counts": {
            str(depth): depths.count(depth) for depth in sorted(set(depths))
        },
        "fallback_count": fallbacks,
        "all_moves_legal_and_tile_invariant": all_legal,
        "warmup": warm,
        "preflight_gate": {
            "states_captured_60": len(states) == TARGET_STATES,
            "changed_at_least_15": changed >= MIN_CHANGED,
            "zero_over_2100ms": over_2100 == 0,
            "all_legal": all_legal,
        },
        "preflight_passed": (
            len(states) == TARGET_STATES
            and changed >= MIN_CHANGED
            and over_2100 == 0
            and all_legal
        ),
        "outcome_fields_read": False,
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "rows": rows,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["preflight_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
