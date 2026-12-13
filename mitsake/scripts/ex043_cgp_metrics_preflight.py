"""Seedless single-position EX043 CGP helper and clock preflight."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.macondo_opponents import (
    CGP_BOT_ORACLE,
    get_macondo_opponent,
    macondo_shell_executable,
    require_cgp_bot_helper,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

DEFAULT_MACONDO = ROOT.parent / ".tools" / "macondo-v0.13.8"
OPENING_CGP = (
    "15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 "
    "AEINRST/ 0/0 0 lex NWL23; ld english;"
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def run_preflight(macondo_dir: Path, helper_path: Path) -> dict:
    macondo_dir = macondo_dir.expanduser().resolve()
    helper_path = helper_path.expanduser().resolve()
    os.environ["MACONDO_CGP_BOT_EXE"] = str(helper_path)
    resolved_helper = require_cgp_bot_helper(macondo_dir).resolve()
    if resolved_helper != helper_path:
        raise RuntimeError(f"EX043 helper resolver selected {resolved_helper}, expected {helper_path}")
    spec = get_macondo_opponent("macondo-hasty-cgp")
    if spec.oracle != CGP_BOT_ORACLE:
        raise RuntimeError("preflight opponent is not a CGP helper oracle")
    lexicon = get_cached_lexicon(default_lexicon_path())
    metrics = []
    started = time.perf_counter()
    candidates = macondo_bot_play(
        OPENING_CGP,
        bot_code=spec.bot_code,
        cgp_bot_exe=resolved_helper,
        macondo_data_dir=macondo_dir,
        timeout=90.0,
        on_bestplay_metrics=metrics.append,
    )
    helper_outer_ms = (time.perf_counter() - started) * 1000.0
    if len(metrics) != 1:
        raise RuntimeError(f"expected one emitted BestPlay metric, received {len(metrics)}")
    metric = metrics[0]
    if isinstance(metric["bestplay_elapsed_ns"], bool) or metric["bestplay_elapsed_ns"] <= 0:
        raise RuntimeError(f"BestPlay emitted zero/invalid telemetry: {metric!r}")
    if metric["context_error"]:
        raise RuntimeError(f"BestPlay reported context error: {metric['context_error']}")
    if len(candidates) != 1:
        raise RuntimeError(f"expected exactly one helper candidate, received {candidates!r}")

    rack = tuple(Tile(ch) for ch in "AEINRST")
    move = parse_macondo_play_line(Board(), candidates[0], lexicon)
    if move.kind != "play":
        raise RuntimeError(f"helper returned non-play action: {candidates[0]!r}")
    legal = generate_plays(Board(), rack, lexicon)
    legal_keys = {candidate.placement_key() for candidate in legal}
    if move.placement_key() not in legal_keys:
        raise RuntimeError(f"helper action is not legal from the opening CGP: {candidates[0]!r}")
    return {
        "status": "PASS",
        "purpose": "seedless_single_CGP_instrumentation_preflight",
        "opponent": spec.opponent_id,
        "bot_code": spec.bot_code,
        "lexicon": lexicon.name,
        "macondo_shell": str(macondo_shell_executable(macondo_dir)),
        "macondo_shell_sha256": _sha256(macondo_shell_executable(macondo_dir)),
        "helper": str(resolved_helper),
        "helper_sha256": _sha256(resolved_helper),
        "resolver_env": "MACONDO_CGP_BOT_EXE",
        "metric_origin": "one parsed BestPlay METRICS_JSON bestplay_elapsed_ns record",
        "bestplay_elapsed_ns": metric["bestplay_elapsed_ns"],
        "bestplay_elapsed_ms": metric["bestplay_elapsed_ns"] / 1_000_000.0,
        "bestplay_context_error": metric["context_error"],
        "helper_outer_wall_ms_separate": helper_outer_ms,
        "candidate_count": len(candidates),
        "selected_candidate": candidates[0],
        "move_kind": move.kind,
        "move_score": move.score,
        "move_placement_key": [list(item) for item in move.placement_key()],
        "legal_candidate_count": len(legal),
        "fallback": False,
        "game_seed_used": None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--helper", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    result = {"status": "FAIL", "purpose": "seedless_single_CGP_instrumentation_preflight"}
    try:
        result = run_preflight(args.macondo_dir, args.helper)
    except Exception as exc:
        result.update({"error_type": type(exc).__name__, "error": str(exc)})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, separators=(",", ":")))
    return 0 if result.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
