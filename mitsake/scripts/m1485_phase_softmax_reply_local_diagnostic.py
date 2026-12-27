"""M1485: phase-conditioned static-equity softmax reply depth-1 diagnostic."""
from __future__ import annotations

import hashlib
import json
import math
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
from scrabble_engine.agents import (  # noqa: E402
    GreedyAgent,
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.evaluate import leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402
from scrabble_engine.search_sampling import mix_seed  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1485_development_diagnostic.json"
SEED_START = 914805001
SEED_LIMIT = 914805120
TARGET = 48
WORLD_START = 148520000
NWORLDS = 4
BOOTSTRAP_SEED = 148500123
BOOTSTRAPS = 20_000
CHAMPION_SEED_BASE = 148500000
TRIAL_START = 148510000
TOP_K = 8


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def boot_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * BOOTSTRAPS) - 1], draws[int(0.975 * BOOTSTRAPS)]]


def evaluate_action(view, move, world_seed: int) -> tuple[float, int]:
    game = m1381.terminal.make_world(view, world_seed)
    game.apply(move)
    scores = m1381.terminal.finish(game, random.Random(world_seed ^ 0x4D313438))
    actor = int(view.player)
    diff = int(scores[actor]) - int(scores[1 - actor])
    return (1.0 if diff > 0 else 0.5 if diff == 0 else 0.0, diff)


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
    changes = 0
    for index, (seed, view) in enumerate(roots):
        agent = SearchAgent(
            seed=CHAMPION_SEED_BASE + index,
            candidates=6, trials=4, rollout_depth=1,
            rollout_depth_ms_cap=2500.0, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity",
            reply_eval="max_score", rollout_utility="legacy",
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
        control = agent.choose(view)

        t0 = time.perf_counter()
        plays = generate_plays(view.board, view.rack, lex)
        moves = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if len(moves) != 6:
            raise SystemExit(f"root {index} expected 6 candidates, got {len(moves)}")
        candidate_values = []
        for ci, move in enumerate(moves):
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col,
                            Tile(placement.letter, placement.is_blank))
            leave = leave_value(remaining_letters(view.rack, move.placements),
                                lexicon_name=view.lexicon.name)
            projected_bag = max(0, int(view.bag_count) - len(move.placements))
            temperature = 6.0 if projected_bag >= 10 else 4.0
            racks = diagnostic_shared_trial_racks(
                view.unseen, view.opponent_rack_size, 4,
                TRIAL_START ^ (index << 8) ^ ci,
            )
            total = 0.0
            for ti, sampled in enumerate(racks):
                shortlist = native_topk_static_equity(after, sampled, lex, k=TOP_K)
                if not shortlist:
                    reply_score = 0
                else:
                    utilities = [eq for eq, _ in shortlist]
                    top_eq = max(utilities)
                    weights = [math.exp((u - top_eq) / temperature) for u in utilities]
                    rng = random.Random(mix_seed(TRIAL_START, index, ci, ti, 0xE485))
                    pick = rng.choices(range(len(shortlist)), weights=weights, k=1)[0]
                    reply = shortlist[pick][1]
                    reply_score = int(reply.score) if reply.kind == "play" else 0
                total += float(move.score) - float(reply_score) + float(leave)
            candidate_values.append(total / 4.0)
        best_idx = max(range(6), key=lambda i: (candidate_values[i], -i))
        if moves[best_idx].score < moves[0].score:
            best_idx = 0
        candidate = moves[best_idx]
        candidate_wall_ms = (time.perf_counter() - t0) * 1000.0

        differs = move_key(candidate) != move_key(control)
        changes += int(differs)
        if differs:
            mp_deltas, spread_deltas = [], []
            for wi in range(NWORLDS):
                wseed = WORLD_START + index * NWORLDS + wi
                cm, cd = evaluate_action(view, control, wseed)
                sm, sd = evaluate_action(view, candidate, wseed)
                mp_deltas.append(sm - cm)
                spread_deltas.append(sd - cd)
            mp_delta = statistics.fmean(mp_deltas)
            spread_delta = statistics.fmean(spread_deltas)
        else:
            mp_delta = 0.0
            spread_delta = 0.0
        public = serialize_view(view)
        rows.append({
            "index": index, "seed": seed,
            "root_sha256": digest(json.dumps(public, sort_keys=True, separators=(",", ":"))),
            "bag_count": int(view.bag_count), "scores": [int(x) for x in view.scores],
            "changed": differs, "candidate_wall_ms": round(candidate_wall_ms, 3),
            "mp_delta": mp_delta, "spread_delta": spread_delta,
        })
        print(json.dumps({"root": index, "seed": seed, "changed": differs,
                          "wall_ms": rows[-1]["candidate_wall_ms"]}), flush=True)

    walls = sorted(r["candidate_wall_ms"] for r in rows)
    p95_index = int(0.95 * (len(walls) - 1))
    mp = [r["mp_delta"] for r in rows]
    spread = [r["spread_delta"] for r in rows]
    result = {
        "experiment": "M1485",
        "stage": "development_phase_softmax_reply_diagnostic",
        "roots": len(rows),
        "paired_worlds": len(rows) * NWORLDS,
        "action_changes": changes,
        "candidate_wall_ms": {
            "mean": round(statistics.fmean(walls), 3),
            "p95": round(walls[p95_index], 3),
            "max": round(walls[-1], 3),
        },
        "mp_delta_mean": statistics.fmean(mp),
        "mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED),
        "spread_delta_mean": statistics.fmean(spread),
        "spread_delta_ci95": boot_ci(spread, BOOTSTRAP_SEED + 1),
        "clock_gate_passed": walls[p95_index] <= 2000.0 and walls[-1] <= 2050.0,
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    gate = {
        "action_changes_at_least_5": changes >= 5,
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
