"""Seedless local root-work profile for pinned Macondo SIMMING and Mitsake."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from profile_klv2_bridge_decision import _view_from_public_trace_row
from scrabble_engine import klv2_reader, native_bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import _encode_row

TRACE = (
    REPO
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "experiments"
    / "M-794_data"
    / "20297462"
    / "control"
    / "turns.jsonl"
)
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_EXE = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-root-work-audit.exe"
PRIMARY_OUT = (
    REPO
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "session_checkpoints"
    / "2026-11-27-root-support-fixed-decision-budget-20297462-simming-eligible-all45-3rep.json"
)
SMOKE_OUT = (
    REPO
    / "ai-vault-scrabble"
    / "AI_Vault"
    / "session_checkpoints"
    / "2026-11-27-root-support-fixed-decision-budget-smoke-20297462.json"
)
METRICS_RE = re.compile(
    r"^METRICS: elapsed_ns=(\d+) ctx_err=(.*?) inferred=(-?\d+) details=(.*)$",
    re.M,
)
ROOTS_RE = re.compile(r"^ROOT_STATS_JSON:(\[.*\])$", re.M)


def _cgp_for_view(view) -> str:  # noqa: ANN001
    board = "/".join(_encode_row(view.board.grid[row]) for row in range(15))
    rack = "".join(tile.letter.lower() if tile.is_blank else tile.letter for tile in view.rack)
    scores = f"{view.scores[view.player]}/{view.scores[1 - view.player]}"
    return f"{board} {rack}/ {scores} {view.consecutive_zeros} lex NWL23; ld english;"


def _macondo_decision(view, position: int, repetition: int, process_timeout: float) -> dict:  # noqa: ANN001
    seed = hashlib.sha256(
        f"root-support-fixed-budget:{position}:{repetition}".encode("ascii")
    ).hexdigest()
    env = os.environ.copy()
    env.update(
        {
            "MACONDO_DIR": str(MACONDO_DIR),
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_DATA_PATH": str(MACONDO_DIR / "data"),
            "MACONDO_BOT_CODE": "SIMMING_BOT",
            "MACONDO_BOT_DECISION_TIMEOUT_SEC": "2.5",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_SEED": seed,
            "MACONDO_BOT_ROOT_WORK_STATS": "1",
        }
    )
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    cgp = _cgp_for_view(view)
    with tempfile.NamedTemporaryFile("w", suffix=".cgp", encoding="utf-8", delete=False) as temp:
        temp.write(cgp)
        cgp_path = Path(temp.name)
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            [str(MACONDO_EXE), str(cgp_path), "SIMMING_BOT"],
            cwd=MACONDO_DIR,
            env=env,
            capture_output=True,
            text=True,
            timeout=process_timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "process_cap_miss": True,
            "process_wall_seconds": time.perf_counter() - started,
            "partial_output_bytes": len(exc.stdout or b"") + len(exc.stderr or b""),
        }
    finally:
        cgp_path.unlink(missing_ok=True)
    output = proc.stdout + "\n" + proc.stderr
    metrics = METRICS_RE.search(output)
    roots_match = ROOTS_RE.search(output)
    if proc.returncode != 0 or metrics is None or roots_match is None:
        raise RuntimeError(
            f"Macondo telemetry failed at position {position}: rc={proc.returncode}; "
            f"stdout_tail={proc.stdout[-1000:]!r}; stderr_tail={proc.stderr[-1000:]!r}"
        )
    roots = json.loads(roots_match.group(1))
    per_root = [
        {
            "first_ply_iterations": int(row["plies"][0]["iterations"]) if row.get("plies") else 0,
            "ignored": bool(row.get("ignored", False)),
        }
        for row in roots
    ]
    elapsed_ns, context_error, inferred, _details = metrics.groups()
    return {
        "return_code": proc.returncode,
        "decision_wall_seconds": int(elapsed_ns) / 1e9,
        "over_2500ms_budget": int(elapsed_ns) > 2_500_000_000,
        "process_wall_seconds": time.perf_counter() - started,
        "context_error": context_error,
        "inferred_racks": int(inferred),
        "root_candidates": len(per_root),
        "realized_root_trials": sum(row["first_ply_iterations"] for row in per_root),
        "ignored_roots": sum(row["ignored"] for row in per_root),
        "root_work": per_root,
    }


def _mitsake_decision(view, position: int, repetition: int) -> dict:  # noqa: ANN001
    agent = SearchAgent(
        seed=position * 100 + repetition,
        candidates=12,
        trials=8,
        candidate_pool="equity_score_union",
        rollout_depth=2,
        rollout_depth_ms_cap=2500.0,
        depth2_inner_eval="static_equity",
        total_decision_deadline_ms=2500.0,
        search_decision_deadline_reserve_ms=50.0,
        exact_endgame=False,
    )
    started = time.perf_counter()
    agent.choose(view)
    elapsed = time.perf_counter() - started
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("Mitsake returned no SearchStats")
    return {
        "decision_wall_seconds": elapsed,
        "over_2500ms_budget": elapsed > 2.5,
        "root_candidates": stats.candidates,
        "realized_root_trials": stats.depth2_trials_full,
        "fallback_depth1_trials": stats.depth2_trials_fallback_depth1,
        "candidate_visits": list(stats.depth2_candidate_visits),
        "deadline_hit": bool(stats.depth2_cap_hit),
        "root_movegen_interrupted": bool(stats.root_movegen_interrupted),
    }


def _summary(rows: list[dict], arm: str) -> dict:
    selected = [row[arm] for row in rows if arm in row]
    if not selected:
        return {}
    walls = [row["decision_wall_seconds"] for row in selected]
    return {
        "calls": len(selected),
        "median_decision_wall_seconds": statistics.median(walls),
        "total_decision_wall_seconds": sum(walls),
        "median_root_candidates": statistics.median(row["root_candidates"] for row in selected),
        "median_realized_root_trials": statistics.median(row["realized_root_trials"] for row in selected),
        "total_realized_root_trials": sum(row["realized_root_trials"] for row in selected),
        "root_trials_per_second": sum(row["realized_root_trials"] for row in selected) / max(sum(walls), 1e-9),
        "calls_over_2500ms_budget": sum(bool(row.get("over_2500ms_budget")) for row in selected),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="one-state, one-pair eligibility run")
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--expected-rows", type=int, default=45)
    parser.add_argument("--process-timeout-sec", type=float, default=5.0)
    args = parser.parse_args()
    output = args.output or (SMOKE_OUT if args.smoke else PRIMARY_OUT)
    if output.exists():
        raise FileExistsError(output)
    if not MACONDO_EXE.is_file() or not MACONDO_DIR.is_dir():
        raise FileNotFoundError("build the pinned local Macondo root-work helper first")
    if not klv2_reader.configured_klv2_path().is_file():
        raise RuntimeError("configured local NWL23 KLV2 table is required")
    import scrabble_native

    os.environ["SCRABBLE_ENGINE"] = "rust"
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    native_bridge._ensure_trie(lexicon)
    if not scrabble_native.nwl23_klv2_loaded():
        raise RuntimeError("local Rust KLV2 table failed preflight")
    source_rows = [
        json.loads(line) for line in args.trace.read_text(encoding="utf-8").splitlines() if line
    ]
    eligible_rows = [
        row
        for row in source_rows
        if int(row["bag_count_before"])
        + int(row["rack_sizes_before"][1 - int(row["player"])])
        > 8
    ]
    views = [_view_from_public_trace_row(row, lexicon) for row in eligible_rows]
    if args.smoke:
        views = views[:1]
        profile_positions = [0]
    else:
        # Eligible row 0 was consumed by the preregistered smoke; never replay it.
        views = views[1:]
        profile_positions = list(range(1, len(views) + 1))
        if len(views) != args.expected_rows:
            raise RuntimeError(
                f"frozen profile expected {args.expected_rows} uninvoked SIMMING-eligible rows, got {len(views)}"
            )

    results: list[dict] = []
    started_all = time.perf_counter()
    repetitions = 1 if args.smoke else 3
    for repetition in range(repetitions):
        for view_index, view in enumerate(views):
            position = profile_positions[view_index]
            arms = ("macondo", "mitsake") if (position + repetition) % 2 == 0 else ("mitsake", "macondo")
            row = {"position": position, "repetition": repetition}
            for arm in arms:
                if arm == "macondo":
                    data = _macondo_decision(view, position, repetition, args.process_timeout_sec)
                    if data.get("process_cap_miss"):
                        row[arm] = data
                        results.append(row)
                        payload = {
                            "status": "MACONDO_PROCESS_CAP_MISS",
                            "profile": "seedless public-state root-work timing",
                            "rows_completed": len(results),
                            "rows": results,
                        }
                        output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
                        return 2
                    row[arm] = data
                else:
                    row[arm] = _mitsake_decision(view, position, repetition)
            results.append(row)
            print(
                json.dumps(
                    {
                        "position": position,
                        "repetition": repetition,
                        "order": arms,
                        "macondo_root_trials": row["macondo"]["realized_root_trials"],
                        "mitsake_root_trials": row["mitsake"]["realized_root_trials"],
                    }
                ),
                flush=True,
            )

    payload = {
        "status": "complete",
        "classification": "fixed decision-time root-work profile; not strength evidence",
        "fixture": str(args.trace),
        "source_use": "public predecision board, scores, player, bag and rack sizes; only unseen > 8; synthetic current rack",
        "lexicon": "NWL23, local authorized environment only",
        "macondo": {
            "version": "v0.13.9",
            "bot": "SIMMING_BOT",
            "threads": 1,
            "minimum_sim_plies": 5,
            "stopping": "standard Stop99",
            "decision_budget_ms": 2500,
            "root_work_unit": "sum of per-root first-ply CandidateStats iterations",
        },
        "mitsake": {
            "engine": "Rust",
            "candidate_pool": "equity_score_union",
            "candidates": 12,
            "trials": 8,
            "depth": 2,
            "inner_reply": "static_equity",
            "decision_budget_ms": 2500,
            "root_work_unit": "completed full depth-2 root trials",
        },
        "work_unit_caveat": "Macondo 5-ply root trajectories and Mitsake 2-ply trials are reported separately; only decision wall budget is common.",
        "repetitions_per_state": repetitions,
        "eligible_trace_row_ordinals": profile_positions,
        "process_timeout_seconds": args.process_timeout_sec,
        "summary": {"macondo": _summary(results, "macondo"), "mitsake": _summary(results, "mitsake")},
        "elapsed_profile_seconds": time.perf_counter() - started_all,
        "platform": platform.platform(),
        "rows": results,
    }
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "output": str(output), "summary": payload["summary"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
