"""M1481: equal-work two-stage adaptive trial allocation local diagnostic."""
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
from scrabble_engine.agents import (  # noqa: E402
    GreedyAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.evaluate import leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_max_play_score_batch,
    native_topk_static_equity,
)
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1481_development_diagnostic.json"
SEED_START = 914801001
SEED_LIMIT = 914801120
TARGET = 48
TRIAL_START = 148100000
WORLD_START = 148120000
NWORLDS = 4
BOOTSTRAP_SEED = 148100123
BOOTSTRAPS = 20_000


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


def selected_with_guard(moves, chosen_index: int):
    chosen = moves[chosen_index]
    if chosen.score < moves[0].score:
        return 0
    return chosen_index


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
        plays = generate_plays(view.board, view.rack, lex)
        moves = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if len(moves) != 6:
            raise SystemExit(f"root {index} expected 6 candidates, got {len(moves)}")
        after_boards = []
        leaves = []
        for move in moves:
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col,
                            Tile(placement.letter, placement.is_blank))
            after_boards.append(after)
            leaves.append(leave_value(remaining_letters(view.rack, move.placements),
                                      lexicon_name=view.lexicon.name))
        all_racks = [
            diagnostic_shared_trial_racks(view.unseen, view.opponent_rack_size, 64,
                                          TRIAL_START ^ (index << 8) ^ ci)
            for ci in range(6)
        ]

        def score_batch(ci: int, trial_indices: tuple[int, ...]) -> list[float]:
            racks = [all_racks[ci][ti] for ti in trial_indices]
            replies = native_max_play_score_batch(after_boards[ci], racks, lex)
            return [float(moves[ci].score - reply.max_score + leaves[ci])
                    for reply in replies]

        # Control wall: 6 candidates x 4 trials.
        t0 = time.perf_counter()
        control_values = [score_batch(ci, (0, 1, 2, 3)) for ci in range(6)]
        control_means = [statistics.fmean(v) for v in control_values]
        control_best = max(range(6), key=lambda i: (control_means[i], -i))
        control_idx = selected_with_guard(moves, control_best)
        control_wall_ms = (time.perf_counter() - t0) * 1000.0

        # Adaptive wall: 2 each -> 2 more to top four -> 2 more to top two.
        t0 = time.perf_counter()
        samples: list[list[float]] = [[], [], [], [], [], []]
        for ci in range(6):
            samples[ci].extend(score_batch(ci, (0, 1)))
        means1 = [statistics.fmean(samples[ci]) for ci in range(6)]
        top4 = sorted(range(6), key=lambda i: (-means1[i], i))[:4]
        for ci in top4:
            samples[ci].extend(score_batch(ci, (2, 3)))
        means2 = [statistics.fmean(samples[ci]) for ci in range(6)]
        top2 = sorted(top4, key=lambda i: (-means2[i], top4.index(i)))[:2]
        for ci in top2:
            samples[ci].extend(score_batch(ci, (4, 5)))
        means3 = [statistics.fmean(samples[ci]) for ci in range(6)]
        cand_best = max(top2, key=lambda i: (means3[i], -top2.index(i)))
        cand_idx = selected_with_guard(moves, cand_best)
        adaptive_wall_ms = (time.perf_counter() - t0) * 1000.0

        # Held-out 40-trial value reference (trials 24-63).
        heldout_means = []
        for ci in range(6):
            vals = score_batch(ci, tuple(range(24, 64)))
            heldout_means.append(statistics.fmean(vals))
        control_ref = heldout_means[control_idx]
        cand_ref = heldout_means[cand_idx]
        changed = move_key(moves[control_idx]) != move_key(moves[cand_idx])
        changes += int(changed)

        # Paired static-equity terminal proxy.
        mp_deltas, spread_deltas = [], []
        for wi in range(NWORLDS):
            wseed = WORLD_START + index * NWORLDS + wi
            vals = {}
            for arm, idx in (("control", control_idx), ("candidate", cand_idx)):
                game = m1381.terminal.make_world(view, wseed)
                game.apply(moves[idx])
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
            "control_idx": control_idx, "candidate_idx": cand_idx,
            "control_top4": top4, "candidate_top2": top2,
            "changed": changed,
            "reference_value_delta": cand_ref - control_ref,
            "control_reference_value": control_ref,
            "candidate_reference_value": cand_ref,
            "control_wall_ms": round(control_wall_ms, 3),
            "candidate_wall_ms": round(adaptive_wall_ms, 3),
            "mp_delta": statistics.fmean(mp_deltas),
            "spread_delta": statistics.fmean(spread_deltas),
            "mp_worlds": mp_deltas, "spread_worlds": spread_deltas,
        })
        print(json.dumps({"root": index, "seed": seed, "changed": changed,
                          "ref_delta": round(cand_ref - control_ref, 3),
                          "cand_wall_ms": rows[-1]["candidate_wall_ms"]}), flush=True)

    ref = [r["reference_value_delta"] for r in rows]
    mp = [r["mp_delta"] for r in rows]
    spread = [r["spread_delta"] for r in rows]
    walls = [r["candidate_wall_ms"] for r in rows]
    result = {
        "experiment": "M1481",
        "stage": "development_adaptive_allocation_diagnostic",
        "roots": len(rows),
        "paired_worlds": len(rows) * NWORLDS,
        "action_changes": changes,
        "reference_value_delta_mean": statistics.fmean(ref),
        "reference_value_delta_ci95": boot_ci(ref, BOOTSTRAP_SEED),
        "mp_delta_mean": statistics.fmean(mp),
        "mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED + 1),
        "spread_delta_mean": statistics.fmean(spread),
        "spread_delta_ci95": boot_ci(spread, BOOTSTRAP_SEED + 2),
        "candidate_wall_ms": {
            "mean": round(statistics.fmean(walls), 3),
            "max": round(max(walls), 3),
        },
        "control_wall_ms": {
            "mean": round(statistics.fmean(r["control_wall_ms"] for r in rows), 3),
            "max": round(max(r["control_wall_ms"] for r in rows), 3),
        },
        "clock_gate_passed": max(walls) <= 2050.0,
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    gate = {
        "action_changes_at_least_8": changes >= 8,
        "reference_delta_positive": result["reference_value_delta_mean"] > 0.0,
        "reference_ci_lower_positive": result["reference_value_delta_ci95"][0] > 0.0,
        "mp_delta_at_least_0_02": result["mp_delta_mean"] >= 0.02,
        "mp_ci_lower_positive": result["mp_delta_ci95"][0] > 0.0,
        "clock_ok": result["clock_gate_passed"],
    }
    result["gate"] = gate
    result["advance_to_native_implementation_consideration"] = all(gate.values())
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_native_implementation_consideration"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
