"""M1336: bounded exact endgame decisions on unused competitive public roots."""
from __future__ import annotations

import hashlib
import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1336_competitive_bagless_exact_value.json"
PREREG = EXP / "M1336_competitive_bagless_exact_value_preregistration.md"
SOURCE_TURNS = EXP / "M1331_main_control_turns.jsonl"
SOURCE_AUDIT = EXP / "M1331_main_control_audit.json"
EXCLUDED_ROOTS = EXP / "M1332_source_roots.json"
VALUE_PROGRESS = EXP / "M1336_exact_value_progress.jsonl"
SOURCE_SEEDS = tuple(range(20303010, 20303050))
DECISION_MS = 2000.0
RESERVE_MS = 20.0
VALUE_BUDGET_MS = 10000
BOOTSTRAP_SEED = 13360101
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.endgame import game_from_public_view  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_solve_exact_bounded  # noqa: E402
from scripts.m1332_competitive_state_disagreement_terminal import (  # noqa: E402
    actor_view_data,
    digest,
)
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402


def root_key(seed: int, game_index: int, turn_index: int) -> str:
    return hashlib.sha256(f"M1336-root:{seed}:{game_index}:{turn_index}".encode()).hexdigest()[:24]


def select_roots(lexicon):
    audit = json.loads(SOURCE_AUDIT.read_text(encoding="utf-8-sig"))
    if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
        raise RuntimeError("M1331 source audit does not authorize public-only use")
    if audit.get("integrity_errors"):
        raise RuntimeError("M1331 source audit contains errors")
    if audit.get("input_sha256", {}).get(SOURCE_TURNS.name) != digest(SOURCE_TURNS):
        raise RuntimeError("M1331 source-turn hash mismatch")
    prior = json.loads(EXCLUDED_ROOTS.read_text(encoding="utf-8-sig"))
    if prior.get("stage") != "FROZEN_OUTCOME_BLIND_ROOT_SAMPLE":
        raise RuntimeError("M1332 excluded-root artifact has unexpected identity")
    excluded = {
        (int(r["seed"]), int(r["game_index"]), int(r["turn_index"]))
        for r in prior["roots"]
    }
    candidates = defaultdict(list)
    source_count = 0
    for line in SOURCE_TURNS.open("r", encoding="utf-8-sig"):
        if not line.strip():
            continue
        row = json.loads(line)
        seed = int(row.get("seed", -1))
        if seed not in SOURCE_SEEDS or row.get("event_type") != "completed_decision" or row.get("agent_id") != "search":
            continue
        data = row.get("public_view_before")
        if not isinstance(data, dict) or int(data.get("bag_count", -1)) != 0:
            continue
        game_index, turn_index = int(row["game_index"]), int(row["turn_index"])
        if (seed, game_index, turn_index) in excluded:
            continue
        unseen = sum(int(v) for v in (data.get("unseen") or {}).values())
        opponent_size = int(data.get("opponent_rack_size", 0))
        rack_total = len(data.get("rack") or []) + opponent_size
        if unseen != opponent_size:
            raise RuntimeError("bagless public unseen/rack invariant failed")
        if not 7 <= rack_total <= 8:
            continue
        view_data = actor_view_data(data)
        view = deserialize_view(view_data, lexicon)
        source_count += 1
        rank = hashlib.sha256(
            f"M1336:{seed}:{game_index}:{turn_index}".encode()
        ).hexdigest()
        candidates[seed].append((rank, {
            "seed": seed,
            "game_index": game_index,
            "turn_index": turn_index,
            "rack_total": rack_total,
            "view_data": view_data,
        }, view))
    selected = [min(rows, key=lambda item: item[0])[1:] for _, rows in sorted(candidates.items())]
    selected.sort(key=lambda x: int(x[0]["seed"]))
    return selected, excluded, source_count


def decide(view, seed: int, threshold: int):
    agent = SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=threshold,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=DECISION_MS,
        search_decision_deadline_reserve_ms=RESERVE_MS,
        search_cooperative_movegen_deadline=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("M1336 search statistics missing")
    return move, {
        "elapsed_ms": elapsed,
        "exact_completed": int(stats.exact_solves) == 1,
        "exact_fallback": bool(stats.exact_endgame_fallback),
        "exact_nodes": int(stats.exact_nodes),
        "exact_ms": float(stats.exact_seconds * 1000.0),
    }


def exact_after(view, move):
    game = game_from_public_view(view)
    root_player = view.player
    game.apply(move)
    if game.over:
        return int(game.scores[root_player] - game.scores[1 - root_player]), True, 0.0
    result, complete, elapsed = native_solve_exact_bounded(
        game, time_budget_ms=VALUE_BUDGET_MS, root_player=root_player,
        max_rack_tiles=8, preserve_completed_root_action=True,
    )
    return int(result.score_diff), bool(complete), float(elapsed)


def source_freeze() -> dict:
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG, SOURCE_TURNS, SOURCE_AUDIT, EXCLUDED_ROOTS,
        ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/endgame.py",
        ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/m692_public_data.py",
        ROOT / "scrabble_engine/native_bridge.py", ROOT / "scrabble_native/src/lib.rs",
        ROOT / "scrabble_native/src/endgame.rs", ROOT / "scrabble_native/src/search.rs",
        default_lexicon_path(), Path(scrabble_native.__file__).resolve(),
    )
    return {
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                    check=True, capture_output=True, text=True).stdout.strip(),
        "files_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in paths},
        "decision_ms": DECISION_MS, "value_solver_budget_ms": VALUE_BUDGET_MS,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if OUT.exists() or VALUE_PROGRESS.exists():
        raise SystemExit("M1336 outputs exist; no exact continuation may be replayed")
    if not PREREG.is_file():
        raise RuntimeError("M1336 preregistration missing")
    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon = get_cached_lexicon(default_lexicon_path())
    frozen = source_freeze()
    selected, excluded, eligible_count = select_roots(lexicon)
    if args.validate_only:
        print(json.dumps({
            "validation": "pass" if len(selected) == 20 else "cohort_gate_fail",
            "eligible_public_states": eligible_count,
            "selected_roots": len(selected),
            "source_clusters": len({int(data["seed"]) for data, _ in selected}),
            "m1332_roots_excluded": len(excluded),
            "source_turn_sha256": frozen["files_sha256"][SOURCE_TURNS.relative_to(REPO).as_posix()],
            "outcomes_read": False,
        }, indent=2))
        return 0
    rows = []
    live = []
    for data, view in selected:
        seed = int(data["seed"])
        stream = int.from_bytes(hashlib.sha256(
            f"M1336-search:{seed}:{data['game_index']}:{data['turn_index']}".encode()
        ).digest()[:8], "big")
        control, control_stats = decide(view, stream, 6)
        candidate, candidate_stats = decide(view, stream, 8)
        changed = (control.kind, control.placement_key(), tuple(control.exchange)) != (
            candidate.kind, candidate.placement_key(), tuple(candidate.exchange)
        )
        row = {
            "root_id": root_key(seed, int(data["game_index"]), int(data["turn_index"])),
            "seed_cluster": seed, "rack_total": int(data["rack_total"]),
            "changed": changed, "control": control_stats, "candidate": candidate_stats,
        }
        rows.append(row)
        live.append((row, view, control, candidate))

    exact_n = sum(r["candidate"]["exact_completed"] for r in rows)
    changed_n = sum(bool(r["changed"]) for r in rows)
    activation = len(rows) == 20 and exact_n >= 12 and changed_n >= 3
    if activation:
        with VALUE_PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
            for row, view, control, candidate in live:
                control_value, control_ok, control_ms = exact_after(view, control)
                if row["changed"]:
                    candidate_value, candidate_ok, candidate_ms = exact_after(view, candidate)
                else:
                    candidate_value, candidate_ok, candidate_ms = control_value, control_ok, control_ms
                row["forced_control_exact"] = control_ok
                row["forced_candidate_exact"] = candidate_ok
                row["value_elapsed_ms"] = [control_ms, candidate_ms]
                row["control_terminal_spread"] = control_value if control_ok else None
                row["candidate_terminal_spread"] = candidate_value if candidate_ok else None
                row["terminal_spread_delta"] = candidate_value - control_value if control_ok and candidate_ok else None
                delta = row["terminal_spread_delta"]
                control_mp = None if not control_ok else 1.0 if control_value > 0 else 0.5 if control_value == 0 else 0.0
                candidate_mp = None if not candidate_ok else 1.0 if candidate_value > 0 else 0.5 if candidate_value == 0 else 0.0
                mp_delta = None if control_mp is None or candidate_mp is None else candidate_mp - control_mp
                progress.write(json.dumps({
                    "root_id": row["root_id"], "seed_cluster": row["seed_cluster"],
                    "changed": row["changed"], "exact_pair": delta is not None,
                    "control_terminal_spread": row["control_terminal_spread"],
                    "candidate_terminal_spread": row["candidate_terminal_spread"],
                    "match_point_delta": mp_delta,
                    "terminal_spread_delta": delta,
                }, allow_nan=False) + "\n")
                progress.flush()

    value_rows = [r for r in rows if r.get("terminal_spread_delta") is not None]
    spread_deltas = [r["terminal_spread_delta"] for r in value_rows]
    wdl_delta = [
        (1.0 if r["candidate_terminal_spread"] > 0 else 0.5 if r["candidate_terminal_spread"] == 0 else 0.0)
        - (1.0 if r["control_terminal_spread"] > 0 else 0.5 if r["control_terminal_spread"] == 0 else 0.0)
        for r in value_rows
    ]
    if len(value_rows) == 20:
        rng = random.Random(BOOTSTRAP_SEED)
        boot = sorted(statistics.fmean(wdl_delta[rng.randrange(20)] for _ in range(20))
                      for _ in range(20_000))
        ci = [boot[499], boot[19499]]
        mean_mp = statistics.fmean(wdl_delta)
    else:
        ci, mean_mp = [None, None], None
    matrix = {c: {b: 0 for b in "WDL"} for c in "WDL"}
    for r in value_rows:
        c = "W" if r["candidate_terminal_spread"] > 0 else "D" if r["candidate_terminal_spread"] == 0 else "L"
        b = "W" if r["control_terminal_spread"] > 0 else "D" if r["control_terminal_spread"] == 0 else "L"
        matrix[c][b] += 1
    result = {
        "experiment": "M1336", "source_freeze": frozen,
        "selected_roots": len(rows), "eligible_public_states": eligible_count,
        "source_clusters": len({r["seed_cluster"] for r in rows}),
        "m1332_roots_excluded": len(excluded),
        "candidate_exact_completed": exact_n, "changed_actions": changed_n,
        "activation_passed": activation,
        "value_complete_roots": len(value_rows),
        "mean_candidate_minus_control_mp": mean_mp,
        "cluster_bootstrap_95": ci,
        "candidate_vs_control_wdl_matrix": matrix,
        "mean_terminal_spread_delta": statistics.fmean(spread_deltas) if spread_deltas else None,
        "gate_passed": activation and len(value_rows) == 20 and mean_mp is not None and ci[0] > 0,
        "strength_inference": False,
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
