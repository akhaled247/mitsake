"""M1335: 6-to-8-tile exact endgame activation and exact action value screen."""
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
OUT = EXP / "M1335_bagless_exact_extension.json"
PREREG = EXP / "M1335_bagless_exact_extension_preregistration.md"
SEEDS = tuple(range(13350001, 13350033))
DECISION_MS = 2000.0
RESERVE_MS = 20.0
VALUE_BUDGET_MS = 10000
BOOTSTRAP_SEED = 13350101
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play, native_solve_exact_bounded  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def source_freeze() -> dict:
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG, ROOT / "scrabble_engine/agents.py",
        ROOT / "scrabble_engine/endgame.py", ROOT / "scrabble_engine/game.py",
        ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_native/src/lib.rs",
        ROOT / "scrabble_native/src/endgame.rs", ROOT / "scrabble_native/src/search.rs",
        default_lexicon_path(),
        Path(scrabble_native.__file__).resolve(),
    )
    return {
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    check=True, capture_output=True, text=True).stdout.strip(),
        "files_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in paths},
        "development_seed_range": [SEEDS[0], SEEDS[-1]],
        "decision_ms": DECISION_MS, "value_solver_budget_ms": VALUE_BUDGET_MS,
    }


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


def root_choice(view, seed: int, threshold: int):
    agent = SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=threshold,
        reject_score_sacrifice_override=True, total_decision_deadline_ms=DECISION_MS,
        search_decision_deadline_reserve_ms=RESERVE_MS,
        search_cooperative_movegen_deadline=True,
    )
    start = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter() - start) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("M1335 decision omitted search statistics")
    return move, {
        "elapsed_ms": elapsed,
        "exact_solves": int(stats.exact_solves),
        "exact_fallback": bool(stats.exact_endgame_fallback),
        "exact_nodes": int(stats.exact_nodes),
        "exact_ms": float(stats.exact_seconds * 1000.0),
    }


def value_after(view, move, root_player: int):
    game = game_from_public_view(view)
    game.apply(move)
    if game.over:
        return game.scores[root_player] - game.scores[1 - root_player], True, 0.0
    result, complete, elapsed = native_solve_exact_bounded(
        game, time_budget_ms=VALUE_BUDGET_MS, root_player=root_player,
        max_rack_tiles=8, preserve_completed_root_action=True,
    )
    return int(result.score_diff), bool(complete), float(elapsed)


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUT}")
    if not PREREG.is_file():
        raise RuntimeError("M1335 preregistration missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon = get_cached_lexicon(default_lexicon_path())
    start = time.perf_counter()
    frozen = source_freeze()
    rows = []
    live_roots = []
    for seed in SEEDS:
        view = collect_root(seed, lexicon)
        root_id = hashlib.sha256(f"M1335:{seed}".encode("ascii")).hexdigest()[:24]
        if view is None:
            rows.append({"root_id": root_id, "complete": False})
            continue
        stream = seed * 37 + 135
        control, control_stats = root_choice(view, stream, 6)
        candidate, candidate_stats = root_choice(view, stream, 8)
        changed = (control.kind, control.placement_key(), tuple(control.exchange)) != (
            candidate.kind, candidate.placement_key(), tuple(candidate.exchange)
        )
        row = {
            "root_id": root_id,
            "complete": True,
            "changed": changed,
            "control": control_stats,
            "candidate": candidate_stats,
            "candidate_exact_completed": candidate_stats["exact_solves"] == 1,
        }
        rows.append(row)
        live_roots.append((row, view, control, candidate))
    roots = [r for r in rows if r["complete"]]
    changed = sum(bool(r.get("changed")) for r in roots)
    candidate_exact = sum(bool(r.get("candidate_exact_completed")) for r in roots)
    activation_passed = len(roots) == 32 and candidate_exact >= 24 and changed >= 4
    if activation_passed:
        for row, view, control, candidate in live_roots:
            control_value, control_complete, control_value_ms = value_after(view, control, view.player)
            if row["changed"]:
                candidate_value, candidate_complete, candidate_value_ms = value_after(
                    view, candidate, view.player
                )
            else:
                candidate_value, candidate_complete, candidate_value_ms = (
                    control_value, control_complete, control_value_ms
                )
            row["forced_control_exact"] = control_complete
            row["forced_candidate_exact"] = candidate_complete
            row["value_elapsed_ms"] = [control_value_ms, candidate_value_ms]
            row["terminal_spread_delta"] = (
                candidate_value - control_value if control_complete and candidate_complete else None
            )
    value_rows = [r for r in roots if r.get("terminal_spread_delta") is not None]
    deltas = [r["terminal_spread_delta"] for r in value_rows]
    mp = [1.0 if d > 0 else 0.5 if d == 0 else 0.0 for d in deltas]
    # Each fresh seed is one root cluster. Value inference requires all 32 exact pairs.
    if len(value_rows) == 32:
        rng = random.Random(BOOTSTRAP_SEED)
        boot = sorted(statistics.fmean(mp[rng.randrange(32)] for _ in range(32))
                      for _ in range(20_000))
        ci = [boot[499], boot[19499]]
        mean_mp = statistics.fmean(mp)
    else:
        ci, mean_mp = [None, None], None
    wdl_transitions = [
        sum(d > 0 for d in deltas), sum(d == 0 for d in deltas), sum(d < 0 for d in deltas)
    ]
    result = {
        "experiment": "M1335", "stage": "BAGLESS_EXACT_EXTENSION_COMPLETE",
        "source_freeze": frozen,
        "roots": len(rows), "selected_roots": len(roots), "value_complete_roots": len(value_rows),
        "changed_actions": changed, "candidate_exact_completed_roots": candidate_exact,
        "candidate_exact_completion_fraction": candidate_exact / max(1, len(roots)),
        "mean_control_decision_ms": statistics.fmean(r["control"]["elapsed_ms"] for r in roots) if roots else None,
        "mean_candidate_decision_ms": statistics.fmean(r["candidate"]["elapsed_ms"] for r in roots) if roots else None,
        "mean_terminal_spread_delta": statistics.fmean(deltas) if deltas else None,
        "candidate_minus_control_mp": mean_mp,
        "cluster_bootstrap_95": ci,
        "candidate_only_win_tie_control_only_win": wdl_transitions,
        "activation_passed": activation_passed,
        "value_gate_passed": len(value_rows) == 32 and mean_mp is not None and ci[0] > 0,
        "gate_passed": activation_passed and len(value_rows) == 32 and mean_mp is not None and ci[0] > 0,
        "value_solver_budget_ms": VALUE_BUDGET_MS,
        "elapsed_seconds": time.perf_counter() - start,
        "hidden_information_persisted": False,
        "root_records": rows,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
