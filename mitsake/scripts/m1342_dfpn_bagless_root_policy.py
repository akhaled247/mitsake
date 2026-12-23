"""M1342: compare DFPN W/D/L root policy with the champion on fresh roots."""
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
PREREG = EXP / "M1342_dfpn_bagless_root_policy_preregistration.md"
OUT = EXP / "M1342_dfpn_bagless_root_policy.json"
SEEDS = range(13420001, 13420129)
MAX_ROOTS = 24
DECISION_MS = 2000.0
DFPN_MS = 1980
NODE_LIMIT = 100_000
VALUE_MS = 10000
BOOTSTRAP_SEED = 13420101
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_best_play,
    native_prove_endgame_outcome_bounded,
    native_solve_endgame_outcome_dfpn_bounded,
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def action_id(move) -> str:
    material = repr((move.kind, move.placement_key(), tuple(move.exchange))).encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def collect_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(180):
        if game.over:
            return None
        view = game.public_view()
        total = len(view.rack) + view.opponent_rack_size
        if view.player == 0 and view.bag_count == 0 and 7 <= total <= 8:
            return view
        move = native_best_play(view.board, view.rack, lexicon).best
        game.apply(move if move is not None else pass_move())
    return None


def champion_choice(view, stream: int):
    agent = SearchAgent(
        seed=stream, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=DECISION_MS,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    started = time.perf_counter()
    action = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("M1342 champion choice has no search stats")
    return action, {
        "decision_wall_ms": wall_ms,
        "exact_completed": int(stats.exact_solves) == 1,
        "exact_fallback": bool(stats.exact_endgame_fallback),
        "exact_nodes": int(stats.exact_nodes),
        "exact_ms": float(stats.exact_seconds * 1000.0),
    }


def dfpn_choice(view, control):
    game = game_from_public_view(view)
    started = time.perf_counter()
    result = native_solve_endgame_outcome_dfpn_bounded(
        game, time_budget_ms=DFPN_MS, root_player=view.player,
        max_rack_tiles=8, node_limit=NODE_LIMIT,
    )
    wall_ms = (time.perf_counter() - started) * 1000.0
    if result["complete"] and result["category"] in (0, 1):
        action = result["move"]
    else:
        action = control
    stats = {key: result[key] for key in (
        "category", "complete", "nodes", "elapsed_ms", "expanded_states",
        "generated_actions", "tt_entries",
    )}
    stats["decision_wall_ms"] = wall_ms
    stats["preserved_champion_action"] = action_id(action) == action_id(control)
    return action, stats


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


def conservative_bootstrap(lower: list[float], upper: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(lower)
    lower_means, upper_means = [], []
    for _ in range(20_000):
        indices = [rng.randrange(n) for _ in range(n)]
        lower_means.append(statistics.fmean(lower[i] for i in indices))
        upper_means.append(statistics.fmean(upper[i] for i in indices))
    lower_means.sort()
    upper_means.sort()
    return [lower_means[499], upper_means[19_499]]


def main() -> int:
    if OUT.exists() or not PREREG.is_file():
        raise SystemExit("M1342 output exists or preregistration is missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lexicon_path)
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG, ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/endgame.py", ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_native/src/endgame.rs", ROOT / "scrabble_native/src/lib.rs",
        lexicon_path, Path(scrabble_native.__file__).resolve(),
    )
    freeze = {
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                   check=True, capture_output=True, text=True).stdout.strip(),
        "sha256": {path.relative_to(REPO).as_posix(): digest(path) for path in paths},
        "development_seed_range": [SEEDS.start, SEEDS.stop - 1],
        "excluded_smoke_seed_range": [13420999, 13421030],
        "max_roots": MAX_ROOTS, "decision_ms": DECISION_MS,
        "dfpn_ms": DFPN_MS, "dfpn_node_limit": NODE_LIMIT, "value_ms": VALUE_MS,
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
        stream = int.from_bytes(hashlib.sha256(f"M1342-search:{seed}".encode()).digest()[:8], "big")
        control, control_stats = champion_choice(view, stream)
        candidate, candidate_stats = dfpn_choice(view, control)
        roots.append({
            "seed_cluster": seed,
            "changed": action_id(control) != action_id(candidate),
            "control_id": action_id(control), "candidate_id": action_id(candidate),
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
        for arm in ("control", "candidate"):
            category, complete, elapsed, nodes = fixed_category(row["view"], row[arm])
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

    n = len(roots)
    lower = [float(row["pair_delta_lower"]) for row in roots]
    upper = [float(row["pair_delta_upper"]) for row in roots]
    ci = conservative_bootstrap(lower, upper) if n >= 20 else [None, None]
    mean_bounds = [statistics.fmean(lower), statistics.fmean(upper)] if roots else [None, None]
    changed = sum(bool(row["changed"]) for row in roots)
    proven_positive = sum(row["pair_delta_lower"] > 0 for row in roots)
    proven_negative = sum(row["pair_delta_upper"] < 0 for row in roots)
    no_wdl_downgrade = all(
        not (row["candidate_terminal"]["category"] == -1
             and row["control_terminal"]["category"] in (0, 1))
        for row in roots if row["changed"]
        and row["candidate_terminal"]["complete"] and row["control_terminal"]["complete"]
    )
    advance = bool(
        n >= 20 and changed >= 4 and proven_positive >= 1 and ci[0] is not None
        and ci[0] > 0 and no_wdl_downgrade
    )
    output_rows = [{key: value for key, value in row.items()
                    if key not in ("view", "control", "candidate")} for row in roots]
    result = {
        "experiment": "M1342", "source_freeze": freeze,
        "eligible_seen": eligible_seen, "roots_analyzed": n,
        "changed_actions": changed, "strictly_proven_positive_roots": proven_positive,
        "strictly_proven_negative_roots": proven_negative,
        "all_root_mp_delta_bounds": mean_bounds,
        "conservative_cluster_bootstrap_95": ci,
        "candidate_dfpn_completions": sum(bool(row["candidate_stats"]["complete"]) for row in roots),
        "candidate_dfpn_nodes_mean": statistics.fmean(row["candidate_stats"]["nodes"] for row in roots) if roots else None,
        "candidate_dfpn_expanded_states_mean": statistics.fmean(row["candidate_stats"]["expanded_states"] for row in roots) if roots else None,
        "candidate_dfpn_tt_entries_max": max((row["candidate_stats"]["tt_entries"] for row in roots), default=0),
        "candidate_mean_decision_wall_ms": statistics.fmean(row["candidate_stats"]["decision_wall_ms"] for row in roots) if roots else None,
        "champion_mean_decision_wall_ms": statistics.fmean(row["control_stats"]["decision_wall_ms"] for row in roots) if roots else None,
        "no_wdl_downgrade": no_wdl_downgrade,
        "advance_to_fresh_strength_panel": advance,
        "elapsed_seconds": time.perf_counter() - started,
        "hidden_information_persisted": False,
        "root_records": output_rows,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
