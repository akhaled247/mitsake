"""M1340: test threshold-8 completed incumbents with censored W/D/L proof."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1340_outcome_endgame_policy_preregistration.md"
OUT = EXP / "M1340_completed_incumbent_wdl.json"
SEEDS = range(13400001, 13400129)
MAX_ROOTS = 24
DECISION_MS = 2000.0
VALUE_MS = 10000
BOOTSTRAP_SEED = 13400101
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_best_play,
    native_prove_endgame_outcome_bounded,
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def action_key(move) -> str:
    payload = repr((move.kind, move.placement_key(), tuple(move.exchange))).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def collect_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(180):
        if game.over:
            return None
        view = game.public_view()
        rack_total = len(view.rack) + view.opponent_rack_size
        if view.player == 0 and view.bag_count == 0 and 7 <= rack_total <= 8:
            return view
        move = native_best_play(view.board, view.rack, lexicon).best
        game.apply(move if move is not None else pass_move())
    return None


def choose(view, stream: int, threshold: int, preserve: bool):
    agent = SearchAgent(
        seed=stream, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=threshold,
        exact_endgame_keep_completed_action=preserve,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=DECISION_MS,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    start = time.perf_counter()
    action = agent.choose(view)
    wall_ms = (time.perf_counter() - start) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("M1340 SearchAgent decision has no stats")
    return action, {
        "decision_wall_ms": wall_ms,
        "exact_completed": int(stats.exact_solves) == 1,
        "exact_fallback": bool(stats.exact_endgame_fallback),
        "exact_nodes": int(stats.exact_nodes),
        "exact_ms": float(stats.exact_seconds * 1000.0),
    }


def fixed_category(view, action):
    game = game_from_public_view(view)
    root = view.player
    game.apply(action)
    if game.over:
        spread = game.scores[root] - game.scores[1 - root]
        return (1 if spread > 0 else 0 if spread == 0 else -1), True, 0.0, 0
    category, nodes, complete, elapsed = native_prove_endgame_outcome_bounded(
        game, root_player=root, time_budget_ms=VALUE_MS, max_rack_tiles=8,
    )
    return category, bool(complete), float(elapsed), int(nodes)


def category_interval(category, complete):
    if not complete:
        return 0.0, 1.0
    return (1.0, 1.0) if category == 1 else (0.5, 0.5) if category == 0 else (0.0, 0.0)


def bootstrap_interval(lower: list[float], upper: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(lower)
    lo_means, hi_means = [], []
    for _ in range(20_000):
        indices = [rng.randrange(n) for _ in range(n)]
        lo_means.append(statistics.fmean(lower[i] for i in indices))
        hi_means.append(statistics.fmean(upper[i] for i in indices))
    lo_means.sort()
    hi_means.sort()
    return [lo_means[499], hi_means[19_499]]


def main() -> int:
    if OUT.exists() or not PREREG.is_file():
        raise SystemExit("M1340 output exists or preregistration is missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lexicon_path)
    import scrabble_native

    frozen_paths = (
        Path(__file__).resolve(), PREREG, ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/endgame.py", ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_native/src/endgame.rs", ROOT / "scrabble_native/src/lib.rs",
        lexicon_path, Path(scrabble_native.__file__).resolve(),
    )
    freeze = {
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                   check=True, capture_output=True, text=True).stdout.strip(),
        "sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in frozen_paths},
        "development_seed_range": [SEEDS.start, SEEDS.stop - 1],
        "max_roots": MAX_ROOTS, "decision_ms": DECISION_MS, "value_ms": VALUE_MS,
    }
    started = time.perf_counter()
    roots = []
    eligible_seen = 0
    for seed in SEEDS:
        view = collect_root(seed, lexicon)
        if view is None:
            continue
        eligible_seen += 1
        if len(roots) >= MAX_ROOTS:
            continue
        stream = int.from_bytes(hashlib.sha256(f"M1340-search:{seed}".encode()).digest()[:8], "big")
        control, control_stats = choose(view, stream, 6, False)
        candidate, candidate_stats = choose(view, stream, 8, True)
        roots.append({
            "seed_cluster": seed,
            "changed": action_key(control) != action_key(candidate),
            "control_id": action_key(control), "candidate_id": action_key(candidate),
            "control_stats": control_stats, "candidate_stats": candidate_stats,
            "view": view, "control": control, "candidate": candidate,
        })

    for row in roots:
        if not row["changed"]:
            row["control_terminal"] = {"category": None, "complete": True,
                                       "elapsed_ms": 0.0, "nodes": 0}
            row["candidate_terminal"] = {"category": None, "complete": True,
                                         "elapsed_ms": 0.0, "nodes": 0}
            row["pair_delta_lower"] = row["pair_delta_upper"] = 0.0
            continue
        proofs = {}
        for arm in ("control", "candidate"):
            cache_key = row[f"{arm}_id"]
            if cache_key not in proofs:
                proofs[cache_key] = fixed_category(row["view"], row[arm])
            category, complete, elapsed, nodes = proofs[cache_key]
            row[f"{arm}_terminal"] = {
                "category": category if complete else None,
                "complete": complete, "elapsed_ms": elapsed, "nodes": nodes,
            }
        c_lo, c_hi = category_interval(
            row["candidate_terminal"]["category"], row["candidate_terminal"]["complete"]
        )
        h_lo, h_hi = category_interval(
            row["control_terminal"]["category"], row["control_terminal"]["complete"]
        )
        row["pair_delta_lower"] = c_lo - h_hi
        row["pair_delta_upper"] = c_hi - h_lo

    eligible = len(roots)
    lower = [float(row["pair_delta_lower"]) for row in roots]
    upper = [float(row["pair_delta_upper"]) for row in roots]
    ci = bootstrap_interval(lower, upper) if eligible >= 20 else [None, None]
    point_bounds = [statistics.fmean(lower), statistics.fmean(upper)] if roots else [None, None]
    changed = sum(bool(row["changed"]) for row in roots)
    proven_positive = sum(row["pair_delta_lower"] > 0 for row in roots)
    proven_negative = sum(row["pair_delta_upper"] < 0 for row in roots)
    continuation_timeouts = sum(
        bool(row["changed"]) and (
            not row["control_terminal"]["complete"]
            or not row["candidate_terminal"]["complete"]
        ) for row in roots
    )
    advance = bool(
        eligible >= 20 and changed >= 4 and proven_positive >= 1
        and ci[0] is not None and ci[0] > 0
    )
    output_rows = [{k: v for k, v in row.items() if k not in ("view", "control", "candidate")}
                   for row in roots]
    result = {
        "experiment": "M1340", "source_freeze": freeze,
        "eligible_seen": eligible_seen, "roots_analyzed": eligible,
        "changed_actions": changed, "continuation_timeout_roots": continuation_timeouts,
        "strictly_proven_positive_roots": proven_positive,
        "strictly_proven_negative_roots": proven_negative,
        "all_root_mp_delta_bounds": point_bounds,
        "conservative_cluster_bootstrap_95": ci,
        "advance_to_fresh_strength_panel": advance,
        "mean_control_decision_ms": statistics.fmean(row["control_stats"]["decision_wall_ms"] for row in roots) if roots else None,
        "mean_candidate_decision_ms": statistics.fmean(row["candidate_stats"]["decision_wall_ms"] for row in roots) if roots else None,
        "candidate_exact_completions": sum(row["candidate_stats"]["exact_completed"] for row in roots),
        "candidate_exact_fallbacks": sum(row["candidate_stats"]["exact_fallback"] for row in roots),
        "elapsed_seconds": time.perf_counter() - started,
        "hidden_information_persisted": False,
        "root_records": output_rows,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
