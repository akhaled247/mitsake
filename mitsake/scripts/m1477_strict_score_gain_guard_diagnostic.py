"""M1477: development diagnostic for strict score-gain guard (no official seeds)."""
from __future__ import annotations

import copy
import json
import math
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import (  # noqa: E402
    GreedyAgent,
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_diagnostic_depth2_trial_value,
)

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1477_development_diagnostic.json"
SEED_START = 914798101
SEED_LIMIT = 914798200
TARGET_VIEWS = 40
REPLICATES = 8
WORLDS = 32
BOOTSTRAPS = 20_000
CHOICE_BASE = 14770101
REF_BASE = 14770201
BOOT_SEED = 14770123


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                     for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def make_agent(seed: int, *, guard: bool) -> SearchAgent:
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
        reject_score_sacrifice_override=guard,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def collect_views(lex) -> list[tuple[int, object]]:
    greedy = GreedyAgent()
    views = []
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(views) >= TARGET_VIEWS:
            break
        game = Game.new(lex, seed=seed)
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        views.append((seed, game.public_view(game.turn)))
    return views


def cluster_interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[499], draws[19_499]]


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    views = collect_views(lex)
    if len(views) != TARGET_VIEWS:
        raise SystemExit(f"expected {TARGET_VIEWS} views, got {len(views)}")
    rows = []
    started = time.perf_counter()
    for v_index, (seed, view) in enumerate(views):
        roots = _rank_search_candidates(
            generate_plays(view.board, view.rack, lex),
            view, candidates=6, candidate_pool="equity",
        )
        if len(roots) != 6:
            raise SystemExit(f"view {seed} expected six equity roots, got {len(roots)}")
        root_ids = {json.dumps(move_key(m), separators=(",", ":")): i
                    for i, m in enumerate(roots)}
        chosen = []
        walls = []
        current_overrides = 0
        strict_changes = 0
        for rep in range(REPLICATES):
            choice_seed = CHOICE_BASE ^ (v_index << 16) ^ rep
            raw_agent = make_agent(choice_seed, guard=False)
            raw_move = raw_agent.choose(view)
            current_agent = make_agent(choice_seed, guard=True)
            current_move = current_agent.choose(view)
            if raw_agent.last_stats is None or current_agent.last_stats is None:
                raise SystemExit("missing SearchStats")
            if (raw_agent.last_stats.completed_trials != 24
                    or current_agent.last_stats.completed_trials != 24):
                raise SystemExit("incomplete trial work")
            if raw_move not in roots or current_move not in roots:
                raise SystemExit("selected move outside six-root support")
            raw_idx = next(i for i, m in enumerate(roots) if move_key(m) == move_key(raw_move))
            current_idx = next(i for i, m in enumerate(roots) if move_key(m) == move_key(current_move))
            # Current guard rejects score < equity_top.score. Strict guard
            # also rejects equal-score, lower-equity non-top overrides.
            expected_current = 0 if (raw_idx != 0 and roots[raw_idx].score < roots[0].score) else raw_idx
            if current_idx != expected_current:
                raise SystemExit(f"current guard parity mismatch at seed {seed}, rep {rep}")
            strict_idx = 0 if (raw_idx != 0 and roots[raw_idx].score <= roots[0].score) else raw_idx
            if current_idx != 0:
                current_overrides += 1
            if strict_idx != current_idx:
                strict_changes += 1
            chosen.append([current_idx, strict_idx])
            walls.append(float(current_agent.last_stats.full_decision_wall_ms or 0.0))

        ref_seed = REF_BASE ^ (v_index << 12)
        racks = diagnostic_shared_trial_racks(
            dict(view.unseen), view.opponent_rack_size, WORLDS, ref_seed
        )
        values = [
            [float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=ref_seed ^ (world * 0x9E3779B1),
                transition="legacy",
            )) for world, rack in enumerate(racks)]
            for move in roots
        ]
        deltas = [
            [values[strict][world] - values[current][world]
             for world in range(WORLDS)]
            for current, strict in chosen
        ]
        rows.append({
            "view_seed": seed,
            "bag_count": view.bag_count,
            "scores": list(view.scores),
            "choice_pairs_current_strict": chosen,
            "current_overrides": current_overrides,
            "strict_changes": strict_changes,
            "position_mean_delta": statistics.fmean(
                v for rep in deltas for v in rep
            ),
            "walls_ms": [round(v, 3) for v in walls],
        })
        print(json.dumps({"view": v_index, "seed": seed,
                          "strict_changes": strict_changes,
                          "current_overrides": current_overrides}), flush=True)

    position_values = [r["position_mean_delta"] for r in rows]
    interval = cluster_interval(position_values, BOOT_SEED)
    changed = sum(r["strict_changes"] for r in rows)
    max_wall = max(max(r["walls_ms"]) for r in rows)
    result = {
        "experiment": "M1477",
        "stage": "development_strict_score_gain_guard_diagnostic",
        "views": len(rows),
        "replicates_per_view": REPLICATES,
        "reference_worlds": WORLDS,
        "decisions": len(rows) * REPLICATES,
        "strict_changed_decisions": changed,
        "strict_changed_fraction": round(changed / (len(rows) * REPLICATES), 4),
        "mean_strict_minus_current_reference_value": statistics.fmean(position_values),
        "view_cluster_bootstrap_ci95": interval,
        "max_decision_wall_ms": max_wall,
        "all_current_guard_parity": True,
        "all_moves_in_six_root_support": True,
        "all_completed_24_trials": True,
        "official_seeds_used": False,
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "gate": {
            "views_40_complete": len(rows) == TARGET_VIEWS,
            "changed_at_least_20": changed >= 20,
            "max_wall_le_2050": max_wall <= 2050.0,
            "mean_positive": statistics.fmean(position_values) > 0.0,
            "ci_lower_positive": interval[0] > 0.0,
        },
        "rows": rows,
    }
    result["advance_to_official_panel"] = all(result["gate"].values())
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["advance_to_official_panel"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
