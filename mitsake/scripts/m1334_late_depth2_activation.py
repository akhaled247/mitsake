"""M1334: late-game depth-two action-change and fallback screen."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M1334_late_depth2_activation.json"
PREREG = REPO / "ai-vault-scrabble/AI_Vault/experiments/M1334_late_depth2_activation_preregistration.md"
SEEDS = tuple(range(13340001, 13340033))
DECISION_MS = 2000.0
INNER_CAP_MS = 1800.0
RESERVE_MS = 20.0
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402


def collect_late_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(160):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 0 <= view.bag_count <= 19 and view.board.tile_count() >= 10:
            return view
        move = native_best_play(view.board, view.rack, lexicon).best
        game.apply(move if move is not None else pass_move())
    return None


def run(view, seed: int, depth: int):
    agent = SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=depth,
        rollout_depth_ms_cap=INNER_CAP_MS, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        pair_trial_samples=True, reject_score_sacrifice_override=True,
        total_decision_deadline_ms=DECISION_MS,
        search_decision_deadline_reserve_ms=RESERVE_MS,
        search_cooperative_movegen_deadline=True,
    )
    start = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter() - start) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("native depth screen omitted SearchStats")
    return move, {
        "elapsed_ms": elapsed,
        "simulations": int(stats.simulations),
        "depth2_trials_full": int(stats.depth2_trials_full),
        "depth2_trials_fallback_depth1": int(stats.depth2_trials_fallback_depth1),
        "depth2_cap_hit": bool(stats.depth2_cap_hit),
        "depth_used": int(stats.rollout_depth_used),
    }


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUT}")
    if not PREREG.is_file():
        raise RuntimeError("M1334 preregistration missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon = get_cached_lexicon(default_lexicon_path())
    start = time.perf_counter()
    rows = []
    for seed in SEEDS:
        view = collect_late_root(seed, lexicon)
        if view is None:
            rows.append({"root_id": hashlib.sha256(f"M1334:{seed}".encode()).hexdigest()[:24],
                         "complete": False})
            continue
        stream = seed * 31 + 134
        control, stats1 = run(view, stream, 1)
        candidate, stats2 = run(view, stream, 2)
        changed = (control.kind, control.placement_key(), tuple(control.exchange)) != (
            candidate.kind, candidate.placement_key(), tuple(candidate.exchange)
        )
        root_id = hashlib.sha256(f"M1334:{seed}".encode()).hexdigest()[:24]
        rows.append({
            "root_id": root_id, "complete": True, "changed": changed,
            "control": stats1, "candidate": stats2,
        })
    complete = [r for r in rows if r["complete"]]
    changed = sum(bool(r.get("changed")) for r in complete)
    fallbacks = sum(r["candidate"]["depth2_trials_fallback_depth1"] > 0 for r in complete)
    result = {
        "experiment": "M1334", "stage": "LATE_DEPTH2_ACTIVATION_COMPLETE",
        "roots": len(rows), "complete_pairs": len(complete), "changed_actions": changed,
        "depth2_fallback_roots": fallbacks,
        "mean_depth1_elapsed_ms": sum(r["control"]["elapsed_ms"] for r in complete) / max(1, len(complete)),
        "mean_depth2_elapsed_ms": sum(r["candidate"]["elapsed_ms"] for r in complete) / max(1, len(complete)),
        "mean_depth2_full_trials": sum(r["candidate"]["depth2_trials_full"] for r in complete) / max(1, len(complete)),
        "activation_passed": len(complete) >= 30 and changed >= 8 and fallbacks <= len(complete) // 4,
        "fallback_gate": "no more than one quarter of complete depth2 roots fall back",
        "elapsed_seconds": time.perf_counter() - start,
        "outcomes_generated": False, "hidden_information_persisted": False,
        "root_records": rows,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
