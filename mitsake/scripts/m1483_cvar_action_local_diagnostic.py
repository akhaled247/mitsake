"""M1483: fixed-alpha lower-tail CVaR vs EV depth-1 action diagnostic."""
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
sys.path[:0] = [str(ROOT / "mitsake")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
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
from scrabble_engine.native_bridge import native_max_play_score_batch  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1483_development_diagnostic.json"
SEED_START = 914803001
SEED_LIMIT = 914803120
TARGET = 48
TRIAL_START = 148300000
BOOTSTRAP_SEED = 148300123
BOOTSTRAPS = 20_000
SELECT_N = 32
HOLDOUT_N = 32
CVAR_K = 8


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


def cvar25(values: list[float]) -> float:
    return statistics.fmean(sorted(values)[:CVAR_K])


def guard_index(moves, index: int) -> int:
    return 0 if moves[index].score < moves[0].score else index


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)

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
        values = []
        for ci, move in enumerate(moves):
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col,
                            Tile(placement.letter, placement.is_blank))
            leave = leave_value(remaining_letters(view.rack, move.placements),
                                lexicon_name=view.lexicon.name)
            racks = diagnostic_shared_trial_racks(
                view.unseen, view.opponent_rack_size, SELECT_N + HOLDOUT_N,
                TRIAL_START ^ (index << 8) ^ ci,
            )
            replies = native_max_play_score_batch(after, racks, lex)
            values.append([float(move.score - reply.max_score + leave) for reply in replies])
        sel = [v[:SELECT_N] for v in values]
        hold = [v[SELECT_N:] for v in values]
        ev_means = [statistics.fmean(v) for v in sel]
        cvar_means = [cvar25(v) for v in sel]
        ev_idx = guard_index(moves, max(range(6), key=lambda i: (ev_means[i], -i)))
        cvar_idx = guard_index(moves, max(range(6), key=lambda i: (cvar_means[i], -i)))
        changed = move_key(moves[ev_idx]) != move_key(moves[cvar_idx])
        changes += int(changed)
        ev_hold_mean = statistics.fmean(hold[ev_idx])
        cv_hold_mean = statistics.fmean(hold[cvar_idx])
        ev_hold_cvar = cvar25(hold[ev_idx])
        cv_hold_cvar = cvar25(hold[cvar_idx])
        public = serialize_view(view)
        rows.append({
            "index": index, "seed": seed,
            "root_sha256": digest(json.dumps(public, sort_keys=True, separators=(",", ":"))),
            "bag_count": int(view.bag_count), "scores": [int(x) for x in view.scores],
            "ev_idx": ev_idx, "cvar_idx": cvar_idx, "changed": changed,
            "heldout_mean_delta": cv_hold_mean - ev_hold_mean,
            "heldout_cvar_delta": cv_hold_cvar - ev_hold_cvar,
            "ev_hold_mean": ev_hold_mean, "cvar_hold_mean": cv_hold_mean,
            "ev_hold_cvar": ev_hold_cvar, "cvar_hold_cvar": cv_hold_cvar,
        })
        print(json.dumps({"root": index, "seed": seed, "changed": changed,
                          "mean_delta": round(rows[-1]["heldout_mean_delta"], 3),
                          "cvar_delta": round(rows[-1]["heldout_cvar_delta"], 3)}), flush=True)

    mean_deltas = [r["heldout_mean_delta"] for r in rows]
    cvar_deltas = [r["heldout_cvar_delta"] for r in rows]
    result = {
        "experiment": "M1483",
        "stage": "development_cvar_action_diagnostic",
        "roots": len(rows),
        "action_changes": changes,
        "heldout_mean_delta_mean": statistics.fmean(mean_deltas),
        "heldout_mean_delta_ci95": boot_ci(mean_deltas, BOOTSTRAP_SEED),
        "heldout_cvar_delta_mean": statistics.fmean(cvar_deltas),
        "heldout_cvar_delta_ci95": boot_ci(cvar_deltas, BOOTSTRAP_SEED + 1),
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    gate = {
        "action_changes_at_least_5": changes >= 5,
        "heldout_mean_not_worse": result["heldout_mean_delta_mean"] >= 0.0,
        "heldout_cvar_positive": result["heldout_cvar_delta_mean"] > 0.0,
        "heldout_cvar_ci_lower_positive": result["heldout_cvar_delta_ci95"][0] > 0.0,
    }
    result["gate"] = gate
    result["advance_to_native_implementation_consideration"] = all(gate.values())
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_native_implementation_consideration"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
