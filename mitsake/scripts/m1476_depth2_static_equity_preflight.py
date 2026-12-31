"""M1476 outcome-blind preflight: depth-2 static-equity inner vs champion."""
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
OUT = EXP / "M1476_development_preflight.json"
WARMUP_SEED = 914797100
SEED_START = 914797101
SEED_LIMIT = 914797200
TARGET_STATES = 60
MIN_CHANGED = 12


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                     for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def make_agent(seed: int, *, candidate: bool) -> SearchAgent:
    kwargs = dict(
        seed=seed,
        candidates=6,
        trials=4,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    if candidate:
        kwargs.update(
            rollout_depth=2,
            rollout_depth_ms_cap=1800.0,
            depth2_inner_eval="static_equity",
        )
    else:
        kwargs.update(rollout_depth=1, rollout_depth_ms_cap=2500.0)
    return SearchAgent(**kwargs)


def after_greedy(lex, seed: int, gt: GreedyAgent, plies: int = 3) -> Game:
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over:
            break
        game.apply(gt.choose(game.public_view()))
    return game


def warmup(lex, gt: GreedyAgent) -> dict:
    game = after_greedy(lex, WARMUP_SEED, gt)
    view = game.public_view(game.turn)
    out = {}
    for candidate in (False, True):
        agent = make_agent(WARMUP_SEED, candidate=candidate)
        t0 = time.perf_counter()
        move = agent.choose(view)
        wall = (time.perf_counter() - t0) * 1000.0
        witness = Game.from_dict(copy.deepcopy(game.to_dict()), lex)
        witness.apply(move)
        witness.assert_tile_invariant()
        out["candidate" if candidate else "control"] = {
            "legal": True, "kind": move.kind, "wall_ms": round(wall, 3),
        }
    return out


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    gt = GreedyAgent()
    warm = warmup(lex, gt)
    states: list[tuple[int, Game]] = []
    games_played = 0
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(states) >= TARGET_STATES:
            break
        games_played += 1
        game = after_greedy(lex, seed, gt)
        if game.over:
            continue
        states.append((seed, game))
    rows = []
    control_times, candidate_times = [], []
    over_2000 = over_2050 = over_2100 = 0
    all_legal = True
    changed = 0
    for index, (seed, game) in enumerate(states):
        view = game.public_view(game.turn)
        state = copy.deepcopy(game.to_dict())
        order = ("control", "candidate") if index % 2 == 0 else ("candidate", "control")
        keys = {}
        row = {"seed": seed, "plies": 3}
        for arm in order:
            agent = make_agent(seed, candidate=(arm == "candidate"))
            t0 = time.perf_counter()
            move = agent.choose(view)
            wall = (time.perf_counter() - t0) * 1000.0
            witness = Game.from_dict(copy.deepcopy(state), lex)
            witness.apply(move)
            witness.assert_tile_invariant()
            key = move_key(move)
            keys[arm] = key
            row["legal"] = True
            if arm == "candidate":
                candidate_times.append(wall)
                over_2000 += int(wall > 2000.0)
                over_2050 += int(wall > 2050.0)
                over_2100 += int(wall > 2100.0)
                st = agent.last_stats
                row.update({
                    "candidate_wall_ms": round(wall, 3),
                    "depth2_cap_hit": bool(st.depth2_cap_hit) if st else None,
                    "fallback_depth1_trials": int(st.depth2_trials_fallback_depth1) if st else None,
                    "decision_overrun_ms": round(float(st.decision_deadline_overrun_ms), 3) if st else None,
                })
            else:
                control_times.append(wall)
                row["control_wall_ms"] = round(wall, 3)
        row["changed"] = keys["control"] != keys["candidate"]
        changed += int(row["changed"])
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
        "experiment": "M1476",
        "stage": "outcome_blind_development_preflight",
        "local_seed_range": [SEED_START, SEED_LIMIT],
        "warmup_seed": WARMUP_SEED,
        "games_played": games_played,
        "states_captured": len(states),
        "changed_states": changed,
        "changed_fraction": round(changed / len(states), 4) if states else 0.0,
        "control_ms": summary(control_times),
        "candidate_ms": summary(candidate_times),
        "candidate_over_2000": over_2000,
        "candidate_over_2050": over_2050,
        "candidate_over_2100": over_2100,
        "all_moves_legal_and_tile_invariant": all_legal,
        "warmup": warm,
        "preflight_gate": {
            "states_captured_60": len(states) == TARGET_STATES,
            "changed_at_least_12": changed >= MIN_CHANGED,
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
