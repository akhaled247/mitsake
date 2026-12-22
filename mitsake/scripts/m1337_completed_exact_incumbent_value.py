"""M1337: value diagnostic for the existing bounded-exact incumbent option."""
from __future__ import annotations

import hashlib
import importlib.util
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
OUT = EXP / "M1337_completed_exact_incumbent_value.json"
PREREG = EXP / "M1337_completed_exact_incumbent_value_preregistration.md"
M1336_SCRIPT = ROOT / "scripts/m1336_competitive_bagless_exact_value.py"
M1336_RESULT = EXP / "M1336_competitive_bagless_exact_value.json"
BOOTSTRAP_SEED = 13370101
DECISION_MS = 2000.0
VALUE_MS = 10000

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_solve_exact_bounded  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_m1336():
    spec = importlib.util.spec_from_file_location("m1336_source", M1336_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen M1336 selector")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def decide(view, seed: int, threshold: int, preserve: bool):
    agent = SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=threshold,
        exact_endgame_keep_completed_action=preserve,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=DECISION_MS,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("M1337 search statistics missing")
    return move, {
        "elapsed_ms": elapsed,
        "exact_completed": int(stats.exact_solves) == 1,
        "exact_fallback": bool(stats.exact_endgame_fallback),
        "exact_nodes": int(stats.exact_nodes),
        "exact_ms": float(stats.exact_seconds * 1000.0),
    }


def action_key(move):
    return move.kind, move.placement_key(), tuple(move.exchange)


def exact_after(view, move):
    game = game_from_public_view(view)
    root = view.player
    game.apply(move)
    if game.over:
        return int(game.scores[root] - game.scores[1 - root]), True, 0.0
    result, complete, elapsed = native_solve_exact_bounded(
        game, time_budget_ms=VALUE_MS, root_player=root,
        max_rack_tiles=8, preserve_completed_root_action=True,
    )
    return int(result.score_diff), bool(complete), float(elapsed)


def bootstrap(deltas: list[float]) -> list[float]:
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(deltas)
    values = sorted(statistics.fmean(deltas[rng.randrange(n)] for _ in range(n)) for _ in range(20_000))
    return [values[499], values[19_499]]


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUT}")
    if not PREREG.is_file() or not M1336_RESULT.is_file():
        raise RuntimeError("M1337 preregistration or M1336 result missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon = get_cached_lexicon(default_lexicon_path())
    m1336 = load_m1336()
    roots, _, eligible = m1336.select_roots(lexicon)
    old = json.loads(M1336_RESULT.read_text(encoding="utf-8-sig"))
    old_rows = old["root_records"]
    if len(roots) != 20 or len(old_rows) != 20:
        raise RuntimeError("M1336 20-root cohort mismatch")

    rows = []
    action_cache = {}
    for (data, view), old_row in zip(roots, old_rows, strict=True):
        seed = int(data["seed"])
        stream = int.from_bytes(hashlib.sha256(
            f"M1336-search:{seed}:{data['game_index']}:{data['turn_index']}".encode()
        ).digest()[:8], "big")
        control, control_stats = decide(view, stream, 6, False)
        baseline, baseline_stats = decide(view, stream, 8, False)
        incumbent, incumbent_stats = decide(view, stream, 8, True)
        reproduced_change = action_key(control) != action_key(baseline)
        if reproduced_change != bool(old_row["changed"]):
            raise RuntimeError(f"M1336 baseline action relation did not reproduce: {old_row['root_id']}")
        if baseline_stats["exact_completed"] != bool(old_row["candidate"]["exact_completed"]):
            raise RuntimeError(f"M1336 exact completion did not reproduce: {old_row['root_id']}")
        row = {
            "root_id": old_row["root_id"], "seed_cluster": seed,
            "control_stats": control_stats, "incumbent_off_stats": baseline_stats,
            "incumbent_on_stats": incumbent_stats,
            "control_action": action_key(control),
            "incumbent_off_action": action_key(baseline),
            "incumbent_on_action": action_key(incumbent),
            "incumbent_changed": action_key(incumbent) != action_key(baseline),
        }
        rows.append((row, view, control, baseline, incumbent))
        for move in (control, baseline, incumbent):
            action_cache[(row["root_id"], action_key(move))] = (view, move)

    values = {}
    for key, (view, move) in action_cache.items():
        spread, complete, elapsed = exact_after(view, move)
        values[key] = {"spread": spread if complete else None,
                       "complete": complete, "elapsed_ms": elapsed}

    for row, _, control, baseline, incumbent in rows:
        rid = row["root_id"]
        row["terminal"] = {
            "control": values[(rid, action_key(control))],
            "incumbent_off": values[(rid, action_key(baseline))],
            "incumbent_on": values[(rid, action_key(incumbent))],
        }

    all_complete = all(
        arm["complete"] for row, *_ in rows for arm in row["terminal"].values()
    )
    changed = sum(bool(row["incumbent_changed"]) for row, *_ in rows)
    result = {
        "experiment": "M1337",
        "source_freeze": {
            "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                check=True, capture_output=True, text=True).stdout.strip(),
            "sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in (
                Path(__file__).resolve(), PREREG, M1336_SCRIPT, M1336_RESULT,
                m1336.SOURCE_TURNS, m1336.SOURCE_AUDIT, m1336.EXCLUDED_ROOTS,
                default_lexicon_path(),
            )},
            "decision_ms": DECISION_MS, "value_ms": VALUE_MS,
        },
        "eligible_public_states": eligible, "roots": len(rows),
        "incumbent_on_changed": changed, "all_forced_continuations_exact": all_complete,
        "root_records": [row for row, *_ in rows],
        "strength_inference": False,
    }
    if all_complete:
        pairs = []
        for row, *_ in rows:
            t = row["terminal"]
            on, off = t["incumbent_on"]["spread"], t["incumbent_off"]["spread"]
            on_mp = 1.0 if on > 0 else 0.5 if on == 0 else 0.0
            off_mp = 1.0 if off > 0 else 0.5 if off == 0 else 0.0
            pairs.append({"mp_delta": on_mp - off_mp, "spread_delta": on - off,
                          "on_spread": on, "off_spread": off})
        mp = [p["mp_delta"] for p in pairs]
        spread = [p["spread_delta"] for p in pairs]
        category = lambda value: "W" if value > 0 else "D" if value == 0 else "L"
        matrix = {candidate: {control: 0 for control in "WDL"} for candidate in "WDL"}
        for p in pairs:
            matrix[category(p["on_spread"])][category(p["off_spread"])] += 1
        result["incumbent_on_vs_off"] = {
            "mean_mp_delta": statistics.fmean(mp),
            "cluster_bootstrap_95": bootstrap(mp),
            "mean_spread_delta": statistics.fmean(spread),
            "transition_matrix_on_rows_off_columns": matrix,
        }
        ci = result["incumbent_on_vs_off"]["cluster_bootstrap_95"]
        result["advance_to_independent_development"] = (
            result["incumbent_on_vs_off"]["mean_mp_delta"] > 0
            and ci[0] > 0 and changed >= 3
            and result["incumbent_on_vs_off"]["mean_spread_delta"] >= 0
        )
    else:
        result["advance_to_independent_development"] = False
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
