"""Run the frozen local-only M650 two-style persistent-filter runtime pilot."""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.opponent_belief import update_persistent_rack_posterior

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-650_refill_dp_runtime.json"
SEEDS = tuple(range(65030201, 65030206))


def _greedy_legal(game: Game) -> Move:
    plays = generate_plays(game.board, game.racks[game.turn], game.lexicon)
    return max(plays, key=lambda move: (move.score, tie_key(move))) if plays else Move(kind="pass")


def main() -> None:
    started = time.perf_counter()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        previous_view = game.public_view(0)
        own_move = _greedy_legal(game)
        game.apply(own_move)
        game.apply(_greedy_legal(game))
        current_view = game.public_view(0)
        posterior = update_persistent_rack_posterior(
            previous_view,
            own_move,
            current_view,
            None,
            rng=random.Random(seed + 1000),
            particle_budget=64,
            temperature=6.0,
            style_leave_coefficients=(1.0, 1.25),
            style_prior=(0.5, 0.5),
        )
        seconds = posterior.sampling_seconds
        row = {
            "seed": seed,
            "update": 1,
            "seconds": seconds,
            "updated": posterior.updated,
            "fallback_reason": posterior.fallback_reason,
            "particle_count": posterior.particle_count,
            "valid_particle_count": posterior.valid_particle_count,
            "ess": posterior.effective_sample_size,
            "rack_weight_sum": sum(weight for _, weight in posterior.particles),
            "style_widths": sorted({len(state.style_log_posterior) for state in posterior.persistent_states}),
        }
        rows.append(row)
        print(json.dumps(row), flush=True)
        if seconds > 1.2 or not posterior.updated:
            break

        previous_view2 = current_view
        own_move2 = _greedy_legal(game)
        game.apply(own_move2)
        game.apply(_greedy_legal(game))
        current_view2 = game.public_view(0)
        second = update_persistent_rack_posterior(
            previous_view2,
            own_move2,
            current_view2,
            posterior.persistent_states,
            rng=random.Random(seed + 2000),
            particle_budget=64,
            temperature=6.0,
            history_length=1,
            style_leave_coefficients=(1.0, 1.25),
            style_prior=(0.5, 0.5),
        )
        row2 = {
            "seed": seed,
            "update": 2,
            "seconds": second.sampling_seconds,
            "updated": second.updated,
            "fallback_reason": second.fallback_reason,
            "particle_count": second.particle_count,
            "valid_particle_count": second.valid_particle_count,
            "ess": second.effective_sample_size,
            "rack_weight_sum": sum(weight for _, weight in second.particles),
            "style_widths": sorted({len(state.style_log_posterior) for state in second.persistent_states}),
        }
        rows.append(row2)
        print(json.dumps(row2), flush=True)
        if second.sampling_seconds > 1.2 or not second.updated:
            break
        if time.perf_counter() - started > 600:
            break

    elapsed = time.perf_counter() - started
    passed = (
        len(rows) == 10
        and all(row["updated"] and row["seconds"] <= 1.2 for row in rows)
        and all(abs(row["rack_weight_sum"] - 1.0) <= 1e-9 for row in rows)
        and all(row["style_widths"] == [2] for row in rows)
        and elapsed <= 600
    )
    result = {
        "experiment_id": "M-650-REFILL-DP-REUSE",
        "seeds": list(SEEDS),
        "updates": rows,
        "elapsed_seconds": elapsed,
        "gate_passed": passed,
        "scope": "local synthetic reachable NWL23 states; no Macondo labels or strength inference",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"gate_passed": passed, "elapsed_seconds": elapsed, "updates": len(rows)}, indent=2))
    if not passed:
        raise SystemExit("M650 local runtime/integration gate failed; do not reserve external seeds")


if __name__ == "__main__":
    main()
