"""Parity and paired M688/M689 latency preflight on fresh public states."""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-689_support_runtime_preflight.json"


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M689 preflight: {OUT}")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.endgame import _clone_for_search
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m688_public_search import M688PublicSearchAgent
    from scrabble_engine.m689_support_search import M689PublicSearchAgent, native_equity_support
    from scrabble_engine.moves import generate_plays, pass_move, tie_key
    from scrabble_engine.evaluate import equity
    from scrabble_engine.native_bridge import _ensure_trie
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    quotas = {"opening": 0, "midgame": 0, "low_bag": 0}
    rows = []
    started = time.monotonic()
    for seed in range(6890001, 6890041):
        if all(value == 4 for value in quotas.values()):
            break
        game = Game.new(lexicon, seed=seed)
        agents = [RandomAgent(seed=seed * 2 + player) for player in range(2)]
        while not game.over and len(game.history) < 120:
            view = game.public_view(game.turn)
            if len(view.rack) == 7:
                phase = ("opening" if view.bag_count >= 70 else
                         "midgame" if view.bag_count >= 20 else
                         "low_bag" if view.bag_count > 0 else None)
                if phase and quotas[phase] < 4:
                    legal = generate_plays(view.board, view.rack, lexicon)
                    reference = sorted(
                        legal,
                        key=lambda move: (equity(view.board, view.rack, move,
                                                lexicon_name=lexicon.name),
                                          move.score, tie_key(move)),
                        reverse=True,
                    )
                    for support_size in (4, 8):
                        native = native_equity_support(game, support_size)
                        native_again = native_equity_support(game, support_size)
                        if native != native_again or len(native) != min(support_size, len(reference)):
                            raise AssertionError("M689 native top-K support is incomplete or nondeterministic")
                        if any(move.placement_key() not in {m.placement_key() for m in legal}
                               for move in native):
                            raise AssertionError("M689 native top-K emitted an illegal action")
                        native_values = [equity(view.board, view.rack, move,
                                                lexicon_name=lexicon.name) for move in native]
                        reference_values = [equity(view.board, view.rack, move,
                                                   lexicon_name=lexicon.name)
                                            for move in reference[:support_size]]
                        if any(abs(a - b) > 1e-9 for a, b in zip(native_values, reference_values)):
                            raise AssertionError("M689 native top-K differs from full legal equity values")
                    control_game, treatment_game = _clone_for_search(game), _clone_for_search(game)
                    control = M688PublicSearchAgent(
                        control_game, seed=seed * 1000 + len(game.history),
                        budget_ms=950, max_simulations=96,
                    )
                    treatment = M689PublicSearchAgent(
                        treatment_game, seed=seed * 1000 + len(game.history),
                        budget_ms=950, max_simulations=96,
                    )
                    control_move = control.choose(control_game.public_view(view.player))
                    treatment_move = treatment.choose(treatment_game.public_view(view.player))
                    control_legal = control_move in legal or (not legal and control_move == pass_move())
                    treatment_legal = treatment_move.placement_key() in {
                        move.placement_key() for move in legal
                    } or (not legal and treatment_move == pass_move())
                    rows.append({
                        "source_seed": seed, "turn_index": len(game.history),
                        "phase": phase, "bag_count": view.bag_count,
                        "legal_play_count": len(legal), "control_ms": control.m688_wall_ms_by_decision[0],
                        "treatment_ms": treatment.m689_wall_ms_by_decision[0],
                        "control_simulations": control.m688_simulations_by_decision[0],
                        "treatment_simulations": treatment.m689_simulations_by_decision[0],
                        "control_legal": control_legal, "treatment_legal": treatment_legal,
                        "control_within_1200ms": control.m688_wall_ms_by_decision[0] <= 1200,
                        "treatment_within_1200ms": treatment.m689_wall_ms_by_decision[0] <= 1200,
                    })
                    quotas[phase] += 1
            game.apply(agents[game.turn].choose(game.public_view(game.turn)))
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M689 source game did not terminate: {seed}")
    if any(value != 4 for value in quotas.values()):
        raise RuntimeError(f"M689 phase fixture quota failed: {quotas}")
    control_times = [row["control_ms"] for row in rows]
    treatment_times = [row["treatment_ms"] for row in rows]
    ratios = [t / c for t, c in zip(treatment_times, control_times)]
    p95 = sorted(treatment_times)[math.ceil(0.95 * len(treatment_times)) - 1]
    legal = all(row["control_legal"] and row["treatment_legal"] for row in rows)
    deadlines = all(row["control_within_1200ms"] and row["treatment_within_1200ms"] for row in rows)
    passed = (legal and deadlines and max(treatment_times) <= 1200 and p95 <= 1000
              and statistics.median(ratios) <= 0.70)
    payload = {
        "experiment": "M689", "status": "PASS" if passed else "FAIL",
        "kind": "support parity/latency only; no selected-move quality or score outcomes",
        "source_seed_range": [6890001, max(row["source_seed"] for row in rows)],
        "phase_counts": quotas, "decision_count": len(rows),
        "support_parity_fixtures": len(rows), "support_parity_checks": len(rows) * 2,
        "control_median_ms": statistics.median(control_times),
        "treatment_median_ms": statistics.median(treatment_times),
        "treatment_p95_ms": p95, "treatment_max_ms": max(treatment_times),
        "median_paired_latency_ratio": statistics.median(ratios),
        "control_median_simulations": statistics.median(r["control_simulations"] for r in rows),
        "treatment_median_simulations": statistics.median(r["treatment_simulations"] for r in rows),
        "legal_moves_all": legal, "all_calls_within_1200ms": deadlines,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "rows": rows, "actions_or_rewards_persisted": False,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k != "rows"}, indent=2))
    if not passed:
        raise SystemExit("M689 support/runtime gates failed; do not reserve Macondo seeds")


if __name__ == "__main__":
    main()
