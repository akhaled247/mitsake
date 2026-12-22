"""Outcome-blind M1319 diagnostic for the guarded-rollout sole-feasible case."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREFIX = "M1319_sole_feasible_root_skip_preflight"
SEEDS = range(13193001, 13193129)
ROOT_LIMIT = 16

sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def root(seed: int, lexicon) -> dict | None:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = [agent(seed * 29), agent(seed * 29 + 1)]
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        eligible = view.player == 0 and view.board.tile_count() >= 8 and 20 <= view.bag_count <= 50
        if eligible:
            ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            if len(ranked) != 6:
                game.apply(agents[view.player].choose(view))
                continue
            score_floor = ranked[0].score
            feasible = [i for i, move in enumerate(ranked) if move.score >= score_floor]
            chosen = agents[view.player].choose(view)
            stats = agents[view.player].last_stats
            if stats is None:
                raise RuntimeError("SearchAgent did not record stats for eligible root")
            return {
                "seed": seed,
                "ply": ply,
                "bag_count": int(view.bag_count),
                "board_tiles": view.board.tile_count(),
                "view": serialize_view(view),
                "ranked_scores": [int(move.score) for move in ranked],
                "feasible_indices": feasible,
                "sole_feasible": len(feasible) == 1,
                "static_notation": notation(view.board, ranked[0]),
                "chosen_notation": notation(view.board, chosen),
                "actual_static": chosen.placement_key() == ranked[0].placement_key(),
                "completed_simulations": int(stats.simulations),
                "rollout_elapsed_ms": float(stats.rollout_elapsed_ms),
                "decision_wall_ms": float(stats.full_decision_wall_ms),
                "deadline_overrun_ms": float(getattr(stats, "decision_deadline_overrun_ms", 0.0)),
            }
        game.apply(agents[view.player].choose(view))
    return None


def main() -> None:
    paths = [EXP / f"{PREFIX}_freeze.json", EXP / f"{PREFIX}_views.json",
             EXP / f"{PREFIX}_progress.jsonl", EXP / f"{PREFIX}_results.json"]
    if any(path.exists() for path in paths):
        raise SystemExit("M1319 is one-shot; refusing output collision")
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lex_path)
    frozen = [Path(__file__).resolve(), ROOT / "scrabble_engine/agents.py",
              ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_native/src/search.rs",
              lex_path, EXP / "M1319_sole_feasible_root_skip_preregistration.md"]
    freeze = {
        "experiment": "M1319", "stage": "FROZEN_BEFORE_VIEW_COLLECTION",
        "seeds": [SEEDS.start, SEEDS.stop - 1], "root_limit": ROOT_LIMIT,
        "input_sha256": {str(p.relative_to(REPO)).replace("\\", "/"): sha256(p)
                         for p in frozen if p.is_relative_to(REPO)},
    }
    paths[0].write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    rows = []
    started = time.perf_counter()
    for seed in SEEDS:
        item = root(seed, lexicon)
        if item is not None:
            rows.append(item)
            with paths[2].open("a", encoding="utf-8", newline="\n") as out:
                out.write(json.dumps({k: v for k, v in item.items() if k != "view"}, separators=(",", ":")) + "\n")
        if len(rows) == ROOT_LIMIT:
            break
    if len(rows) != ROOT_LIMIT or len({r["seed"] for r in rows}) != ROOT_LIMIT:
        raise RuntimeError(f"collected {len(rows)}/{ROOT_LIMIT} distinct roots")
    paths[1].write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    sole = [row for row in rows if row["sole_feasible"]]
    result = {
        "experiment": "M1319", "status": "outcome_blind_preflight",
        "roots": len(rows), "sole_feasible_roots": len(sole),
        "sole_feasible_fraction": len(sole) / len(rows),
        "sole_feasible_actual_static": sum(row["actual_static"] for row in sole),
        "sole_feasible_nonstatic": sum(not row["actual_static"] for row in sole),
        "sole_feasible_completed_simulations": sum(row["completed_simulations"] for row in sole),
        "sole_feasible_mean_rollout_ms": (
            sum(row["rollout_elapsed_ms"] for row in sole) / len(sole) if sole else None
        ),
        "mean_decision_wall_ms": sum(row["decision_wall_ms"] for row in rows) / len(rows),
        "deadline_overruns": sum(row["deadline_overrun_ms"] > 0 for row in rows),
        "preflight_gate_pass": len(sole) >= 4 and all(row["actual_static"] for row in sole),
        "elapsed_seconds": time.perf_counter() - started,
        "strength_inference": False,
    }
    paths[3].write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
