"""M1480: fresh local majority-of-three independent depth-1 search diagnostic."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1480_development_diagnostic.json"
SEED_START = 914800001
SEED_LIMIT = 914800120
TARGET = 48
REPLICATES = 3
NWORLDS = 4
WORLD_START = 148020000
BOOTSTRAP_SEED = 148000123
BOOTSTRAPS = 20_000


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def make_agent(seed: int) -> SearchAgent:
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
    )


def boot_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * BOOTSTRAPS) - 1], draws[int(0.975 * BOOTSTRAPS)]]


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    m1381.LEXICON = lex
    m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity

    greedy = GreedyAgent()
    roots = []
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(roots) >= TARGET:
            break
        game = Game.new(lex, seed=seed)
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        roots.append((seed, game.public_view(game.turn)))
    if len(roots) != TARGET:
        raise SystemExit(f"expected {TARGET} roots, got {len(roots)}")

    started = time.perf_counter()
    rows = []
    changed = 0
    for index, (seed, view) in enumerate(roots):
        actions = []
        walls = []
        for rep in range(REPLICATES):
            agent = make_agent(148000000 ^ (index << 8) ^ rep)
            t0 = time.perf_counter()
            move = agent.choose(view)
            wall = (time.perf_counter() - t0) * 1000.0
            if agent.last_stats is None or agent.last_stats.completed_trials != 24:
                raise SystemExit(f"incomplete trials at root {index} rep {rep}")
            actions.append(move)
            walls.append(wall)
        keys = [move_key(m) for m in actions]
        counts = {key: keys.count(key) for key in keys}
        if keys[0] in keys[1:] and counts[keys[0]] >= 2:
            chosen = actions[0]
        elif keys[1] == keys[2]:
            chosen = actions[1]
        else:
            chosen = actions[0]
        control = actions[0]
        differs = move_key(chosen) != move_key(control)
        changed += int(differs)

        mp_deltas, spread_deltas = [], []
        for wi in range(NWORLDS):
            wseed = WORLD_START + index * NWORLDS + wi
            vals = {}
            for arm, move in (("control", control), ("candidate", chosen)):
                game = m1381.terminal.make_world(view, wseed)
                game.apply(move)
                scores = m1381.terminal.finish(game, random.Random(wseed ^ 0x4D313438))
                actor = int(view.player)
                diff = int(scores[actor]) - int(scores[1 - actor])
                vals[arm] = (1.0 if diff > 0 else 0.5 if diff == 0 else 0.0, diff)
            mp_deltas.append(vals["candidate"][0] - vals["control"][0])
            spread_deltas.append(vals["candidate"][1] - vals["control"][1])
        public = serialize_view(view)
        rows.append({
            "index": index, "seed": seed,
            "root_sha256": digest(json.dumps(public, sort_keys=True, separators=(",", ":"))),
            "bag_count": int(view.bag_count), "scores": [int(x) for x in view.scores],
            "action_keys": [digest(json.dumps(list(k), separators=(",", ":"))) for k in keys],
            "agreement": len(set(keys)),
            "changed": differs,
            "replicate_walls_ms": [round(x, 3) for x in walls],
            "candidate_wall_ms": round(sum(walls), 3),
            "mp_delta": statistics.fmean(mp_deltas),
            "spread_delta": statistics.fmean(spread_deltas),
            "mp_worlds": mp_deltas, "spread_worlds": spread_deltas,
        })
        print(json.dumps({"root": index, "seed": seed, "changed": differs,
                          "candidate_wall_ms": rows[-1]["candidate_wall_ms"]}), flush=True)

    cand_walls = sorted(r["candidate_wall_ms"] for r in rows)
    p95_index = int(0.95 * (len(cand_walls) - 1))
    mp = [r["mp_delta"] for r in rows]
    spread = [r["spread_delta"] for r in rows]
    result = {
        "experiment": "M1480",
        "stage": "development_terminal_proxy_diagnostic",
        "roots": len(rows),
        "paired_worlds": len(rows) * NWORLDS,
        "action_changes": changed,
        "candidate_wall_ms": {
            "mean": round(statistics.fmean(cand_walls), 3),
            "p50": round(cand_walls[len(cand_walls) // 2], 3),
            "p95": round(cand_walls[p95_index], 3),
            "max": round(cand_walls[-1], 3),
        },
        "mp_delta_mean": statistics.fmean(mp),
        "mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED),
        "spread_delta_mean": statistics.fmean(spread),
        "spread_delta_ci95": boot_ci(spread, BOOTSTRAP_SEED + 1),
        "agreement_three_distinct": sum(r["agreement"] == 3 for r in rows),
        "agreement_two_same": sum(r["agreement"] == 2 for r in rows),
        "agreement_unanimous": sum(r["agreement"] == 1 for r in rows),
        "clock_gate_passed": cand_walls[p95_index] <= 2000.0 and cand_walls[-1] <= 2050.0,
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    gate = {
        "action_changes_at_least_5": changed >= 5,
        "clock_ok": result["clock_gate_passed"],
        "mp_delta_at_least_0_02": result["mp_delta_mean"] >= 0.02,
        "mp_ci_lower_positive": result["mp_delta_ci95"][0] > 0.0,
    }
    result["gate"] = gate
    result["advance_to_native_implementation_consideration"] = all(gate.values())
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_native_implementation_consideration"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
