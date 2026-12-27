"""Local activation/clock check for the opt-in anytime win-certificate hybrid.

Runs the actual SearchAgent at the five archived crossing decisions with
exact_endgame_anytime_tiles=14 and exact_endgame_anytime_win_certificate_ms=500
and verifies chosen actions, clock overrun, and certificate activation.
Exploration/development only; no official seeds, external games, or strength
claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\GitHub\scrabble")
if str(ROOT / "mitsake") not in sys.path:
    sys.path.insert(0, str(ROOT / "mitsake"))
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
os.environ.setdefault("MITSAKE_SEARCH_PARALLEL_WORKERS", "4")
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import _ensure_trie

CERT = ROOT / "docs/research/discovery/ANYTIME_EXACT_WIN_CERTIFICATE_2026-12-27.json"
EXPERIMENTS = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
DEFAULT_OUT = (
    ROOT
    / "docs/research/discovery/ANYTIME_EXACT_WIN_CERT_HYBRID_ACTIVATION_2026-12-27.json"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def engine_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


def key_from_payload(payload):
    if payload is None:
        return None
    if payload["kind"] == "pass":
        return ("pass",)
    if payload["kind"] == "exchange":
        return ("exchange", tuple(sorted(payload["exchange"])))
    return (
        "play",
        tuple(
            sorted(
                (int(p["row"]), int(p["col"]), str(p["letter"]), bool(p.get("is_blank", False)))
                for p in payload["placements"]
            )
        ),
    )


def key_from_move(move):
    if move.kind == "pass":
        return ("pass",)
    if move.kind == "exchange":
        return ("exchange", tuple(sorted(move.exchange)))
    return (
        "play",
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter), bool(p.is_blank))
                for p in move.placements
            )
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--anytime-tiles", type=int, default=14)
    parser.add_argument("--win-certificate-ms", type=int, default=500)
    parser.add_argument("--total-deadline-ms", type=float, default=2000.0)
    parser.add_argument("--reserve-ms", type=float, default=20.0)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    lex = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lex)
    cert = json.loads(CERT.read_text(encoding="utf-8"))
    rows = cert["rows"]
    records = {}
    input_files = {CERT.relative_to(ROOT).as_posix(): sha256(CERT)}
    for source in sorted({r["source"] for r in rows}):
        path = EXPERIMENTS / source
        input_files[path.relative_to(ROOT).as_posix()] = sha256(path)
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                raw = json.loads(line)
                key = (
                    source,
                    int(raw["seed"]),
                    int(raw["game_index"]),
                    int(raw["turn_index"]),
                )
                if raw.get("agent_id") == "search":
                    records[key] = raw
    out_rows = []
    for row in rows:
        key = (
            row["source"],
            int(row["seed"]),
            int(row["game_index"]),
            int(row["turn_index"]),
        )
        raw = records[key]
        view = deserialize_view(raw["public_view_before"], lex)
        # Fresh disjoint nonofficial diagnostic RNG; archived seed is join
        # metadata only and is never passed to an agent.
        diagnostic_seed = 916200000 + len(out_rows)
        agent = SearchAgent(
            seed=diagnostic_seed,
            candidates=6,
            trials=4,
            exact_endgame=True,
            exact_endgame_tile_threshold=6,
            exact_endgame_anytime_tiles=args.anytime_tiles,
            exact_endgame_anytime_win_certificate_ms=args.win_certificate_ms,
            total_decision_deadline_ms=args.total_deadline_ms,
            search_decision_deadline_reserve_ms=args.reserve_ms,
            search_cooperative_movegen_deadline=True,
        )
        started = time.perf_counter()
        move = agent.choose(view)
        wall_ms = (time.perf_counter() - started) * 1000.0
        expected_fast = key_from_payload(row["fast_reference"]["winning_action"])
        expected_legacy = key_from_payload(row["legacy_outcome_root"]["move"])
        chosen_key = key_from_move(move)
        stats = agent.last_stats
        out_rows.append(
            {
                "source": row["source"],
                "archived_seed_join_key": int(row["seed"]),
                "diagnostic_seed": diagnostic_seed,
                "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]),
                "wall_ms": round(wall_ms, 1),
                "decision_deadline_overrun_ms": round(
                    float(stats.decision_deadline_overrun_ms), 3
                ),
                "chosen_kind": move.kind,
                "chosen_score": int(getattr(move, "score", 0) or 0),
                "matches_fast_winning_action": chosen_key == expected_fast,
                "matches_legacy_winning_action": chosen_key == expected_legacy,
                "exact_solves": int(stats.exact_solves),
                "exact_nodes": int(stats.exact_nodes),
                "exact_seconds": round(float(stats.exact_seconds), 6),
                "win_cert_attempted": bool(stats.exact_win_certificate_attempted),
                "win_cert_completed": bool(stats.exact_win_certificate_completed),
                "win_cert_nodes": int(stats.exact_win_certificate_nodes),
                "win_cert_seconds": round(
                    float(stats.exact_win_certificate_seconds), 6
                ),
                "exact_endgame_fallback": bool(stats.exact_endgame_fallback),
            }
        )
        print(json.dumps(out_rows[-1]), flush=True)
    summary = {
        "rows": len(out_rows),
        "all_winning_actions": all(
            r["matches_fast_winning_action"] for r in out_rows
        ),
        "max_wall_ms": max(r["wall_ms"] for r in out_rows),
        "max_overrun_ms": max(
            r["decision_deadline_overrun_ms"] for r in out_rows
        ),
        "win_cert_attempts": sum(r["win_cert_attempted"] for r in out_rows),
        "win_cert_completed": sum(r["win_cert_completed"] for r in out_rows),
    }
    artifact = {
        "schema": "mitsake-anytime-win-cert-hybrid-activation/v1",
        "stage": "exploration_mechanism_development",
        "claim_scope": "local_activation_clock_only_no_official_seeds_no_panel",
        "engine_revision": engine_revision(),
        "input_provenance": input_files,
        "config": {
            "anytime_tiles": args.anytime_tiles,
            "win_certificate_ms": args.win_certificate_ms,
            "total_deadline_ms": args.total_deadline_ms,
            "reserve_ms": args.reserve_ms,
            "diagnostic_seed_base": 916200000,
            "archive_seed_use": "join key only; never passed to an agent",
            "prior_temp_archived_seed_check": "excluded from decision evidence; rerun with fresh diagnostic seeds",
        },
        "summary": summary,
        "rows": out_rows,
    }
    args.out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(args.out), "summary": summary}, indent=2))


if __name__ == "__main__":
    main()
