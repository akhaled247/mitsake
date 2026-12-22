"""M1333: test whether extra depth-one trials change late-game root choices."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M1333_late_rollout_budget_activation.json"
SEEDS = tuple(range(13330001, 13330033))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402


def action_key(move) -> tuple:
    if move.kind == "play":
        return ("play", move.placement_key())
    if move.kind == "exchange":
        return ("exchange", tuple(sorted(move.exchange)))
    return ("pass",)


def collect_late_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(160):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 0 <= view.bag_count <= 19 and view.board.tile_count() >= 10:
            return view
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def evaluate(view, seed: int, trials: int):
    agent = SearchAgent(
        seed=seed,
        candidates=6,
        trials=trials,
        rollout_depth=1,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        exact_endgame=False,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )
    move = agent.choose(view)
    stats = agent.last_stats
    expected = 6 * trials
    complete = stats is not None and stats.simulations == expected
    return action_key(move), complete, int(stats.simulations) if stats else 0, float(stats.native_search_call_ms) if stats else 0.0


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUT}")
    import os

    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.perf_counter()
    complete = changed = 0
    records = []
    for seed in SEEDS:
        view = collect_late_root(seed, lexicon)
        if view is None:
            records.append({"seed": seed, "complete": False})
            continue
        control = evaluate(view, seed * 19 + 4, 4)
        candidate = evaluate(view, seed * 19 + 16, 16)
        ok = control[1] and candidate[1]
        complete += int(ok)
        switched = control[0] != candidate[0] if ok else False
        changed += int(switched)
        root_id = hashlib.sha256(f"M1333:{seed}".encode("ascii")).hexdigest()[:24]
        records.append({
            "root_id": root_id,
            "complete": ok,
            "control_trials": control[2],
            "candidate_trials": candidate[2],
            "control_ms": round(control[3], 6),
            "candidate_ms": round(candidate[3], 6),
            "changed": switched,
        })
    result = {
        "experiment": "M1333",
        "stage": "LATE_TRIAL_ACTIVATION_COMPLETE",
        "roots": len(SEEDS),
        "complete_pairs": complete,
        "changed_actions": changed,
        "activation_gate": "at least 8 changed actions among 30 complete root pairs",
        "activation_passed": complete >= 30 and changed >= 8,
        "mean_control_native_ms": sum(r.get("control_ms", 0) for r in records) / max(complete, 1),
        "mean_candidate_native_ms": sum(r.get("candidate_ms", 0) for r in records) / max(complete, 1),
        "elapsed_seconds": time.perf_counter() - started,
        "root_records": records,
        "outcomes_generated": False,
        "hidden_information_persisted": False,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
