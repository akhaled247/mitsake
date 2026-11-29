"""M816: compare the opt-in bagless horizon route with local Macondo endgame choices."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"

import scrabble_native
from scrabble_engine.agents import GreedyAgent, SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
OUT = VAULT / "external_runs" / "M816"
PREREG = VAULT / "experiments" / "M-816_bagless_endgame_oracle_preregistration.md"
FREEZE = OUT / "m816_source_freeze.json"
POSITIONS = OUT / "m816_positions.json"
RESULTS = OUT / "m816_results.json"
PROGRESS = OUT / "m816_progress.jsonl"
TRACE = OUT / "m816_macondo_trace.jsonl"
SEEDS = tuple(range(8160101, 8160121))
TARGET = 8
CAPTURE_CAP_S = 300.0
TOTAL_TILES_BAND = (7, 10)
MACONDO_HELPER = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO_DATA = ROOT / ".tools" / "macondo-v0.13.9"
MACONDO_KWG = MACONDO_DATA / "data" / "lexica" / "gaddag" / "NWL23.kwg"
MACONDO_KLV = MACONDO_DATA / "data" / "lexica" / "gaddag" / "NWL23.klv2"
LOCAL_LEXICON = default_lexicon_path()
DECISION_MS = 6000.0
MACONDO_DECISION_S = 15.0
MACONDO_OUTER_S = 20.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M816 artifact: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def canonical(move) -> dict[str, object]:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        "exchange": list(move.exchange),
    }


def apply_check(state: dict, lexicon, move) -> None:
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()


def seedless_capture(lexicon) -> tuple[list[dict], dict]:
    started = time.monotonic()
    positions: list[dict] = []
    attempts: list[dict] = []
    greedy = GreedyAgent()
    for seed in SEEDS:
        if len(positions) >= TARGET or time.monotonic() - started >= CAPTURE_CAP_S:
            break
        game = Game.new(lexicon, seed=seed)
        captured = False
        for turn_index in range(160):
            if game.over:
                break
            if not game.bag and TOTAL_TILES_BAND[0] <= len(game.racks[0]) + len(game.racks[1]) <= TOTAL_TILES_BAND[1]:
                state = game.to_dict()
                positions.append({
                    "seed": seed,
                    "turn_index": turn_index,
                    "band": "bagless-7-to-10",
                    "state": state,
                    "descriptor": {
                        "bag_count": len(game.bag),
                        "rack_sizes": [len(rack) for rack in game.racks],
                        "total_rack_tiles": len(game.racks[0]) + len(game.racks[1]),
                        "board_tiles": game.board.tile_count(),
                        "legal_root_plays": len(generate_plays(game.board, game.racks[game.turn], lexicon)),
                    },
                })
                captured = True
                break
            view = game.public_view(game.turn)
            move = None
            bag_count = len(game.bag)
            if 1 < bag_count <= 20:
                singles = [p for p in generate_plays(view.board, view.rack, lexicon) if len(p.placements) == 1]
                if singles:
                    move = max(singles, key=lambda p: (p.score, tuple((x.row, x.col, x.letter, x.is_blank) for x in p.placements)))
            if move is None:
                move = greedy.choose(view)
            game.apply(move)
            game.assert_tile_invariant()
        attempts.append({"seed": seed, "captured": captured, "turns": turn_index + 1})
        print(json.dumps({"capture_seed": seed, "captured": captured, "total_positions": len(positions)}, sort_keys=True), flush=True)
    return positions, {
        "elapsed_seconds": time.monotonic() - started,
        "attempted_seeds": [row["seed"] for row in attempts],
        "attempts": attempts,
        "target": TARGET,
        "target_met": len(positions) == TARGET,
    }


def source_freeze() -> dict:
    import scrabble_native as native

    paths = [
        PREREG,
        Path(__file__).resolve(),
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_cgp.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_client.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_move.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        Path(native.__file__).resolve(),
        Path(LOCAL_LEXICON).resolve(),
        MACONDO_HELPER,
        MACONDO_KWG,
        MACONDO_KLV,
    ]
    files = []
    for path in paths:
        if not path.is_file():
            raise RuntimeError(f"required M816 input missing: {path}")
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = str(path)
        files.append({"path": label, "sha256": sha256_file(path), "bytes": path.stat().st_size})
    return {
        "experiment": "M816",
        "frozen_before_capture_and_evaluation": True,
        "files": files,
        "seeds": list(SEEDS),
        "target_positions": TARGET,
        "capture_cap_seconds": CAPTURE_CAP_S,
        "tile_band": list(TOTAL_TILES_BAND),
        "macondo_bot_code": "SIMMING_BOT",
        "macondo_decision_timeout_seconds": MACONDO_DECISION_S,
        "macondo_outer_timeout_seconds": MACONDO_OUTER_S,
        "mitsake_decision_cap_ms": DECISION_MS,
        "worker_policy": "Macondo helper's own pinned defaults; no attempt to equalize this diagnostic",
        "scope": "local development positions only; no match, official seed, cloud transfer, or promotion",
    }


def run_agent(state: dict, lexicon, *, index: int, treatment: bool) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=81610000 + index,
        candidates=12,
        trials=16,
        exact_endgame_tile_threshold=6,
        rollout_depth=2,
        rollout_depth_ms_cap=DECISION_MS,
        candidate_pool="equity_score_union",
        bagless_horizon_endgame=treatment,
    )
    wall0, cpu0 = time.perf_counter(), time.process_time()
    move = agent.choose(view)
    wall_ms = 1000.0 * (time.perf_counter() - wall0)
    cpu_ms = 1000.0 * (time.process_time() - cpu0)
    if move is None:
        raise RuntimeError("Mitsake returned no move")
    apply_check(state, lexicon, move)
    stats = agent.last_stats
    return {
        "action": canonical(move),
        "wall_ms": wall_ms,
        "process_cpu_ms": cpu_ms,
        "legal_and_invariant": True,
        "diagnostics": {
            "bagless_horizon_calls": stats.bagless_horizon_calls if stats else 0,
            "completed_depth": stats.bagless_horizon_completed_depth if stats else 0,
            "nodes": stats.bagless_horizon_nodes if stats else 0,
            "fallback": stats.bagless_horizon_fallback if stats else False,
        },
    }


def run_macondo(state: dict, lexicon, *, index: int) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    on_turn = game.turn
    cgp = game_to_cgp(game, on_turn=on_turn, lexicon="NWL23", hide_opponent_rack=False)
    env_keys = ("MACONDO_BOT_DECISION_TIMEOUT_SEC", "MACONDO_BOT_MASTER_SEED", "MITSAKE_MACONDO_HELPER_TRACE_JSONL")
    old = {key: os.environ.get(key) for key in env_keys}
    os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(MACONDO_DECISION_S)
    os.environ["MACONDO_BOT_MASTER_SEED"] = hashlib.sha256(f"M816:{index}".encode()).hexdigest()
    os.environ["MITSAKE_MACONDO_HELPER_TRACE_JSONL"] = str(TRACE)
    wall0 = time.perf_counter()
    try:
        lines = macondo_bot_play(
            cgp,
            bot_code="SIMMING_BOT",
            cgp_bot_exe=MACONDO_HELPER,
            macondo_data_dir=MACONDO_DATA,
            timeout=MACONDO_OUTER_S,
        )
    finally:
        for key, value in old.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    elapsed_ms = 1000.0 * (time.perf_counter() - wall0)
    if len(lines) != 1:
        raise RuntimeError(f"expected one Macondo decision, got {lines!r}")
    move = parse_macondo_play_line(game.board, lines[0], lexicon)
    apply_check(state, lexicon, move)
    return {"action": canonical(move), "wall_ms": elapsed_ms, "legal_and_invariant": True, "cgp_sha256": hashlib.sha256(cgp.encode()).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("M816 preregistration missing or Rust engine unavailable")
    if any(path.exists() for path in (FREEZE, POSITIONS, RESULTS, PROGRESS, TRACE)):
        raise SystemExit("refusing to overwrite M816 artifacts")
    if not MACONDO_HELPER.is_file() or not MACONDO_KWG.is_file() or not MACONDO_KLV.is_file():
        raise SystemExit("pinned local Macondo helper or NWL23 data missing")
    if not hasattr(scrabble_native, "evaluate_bounded_peg_endgame_root_candidates_broad_screen"):
        raise SystemExit("M808/M809 native bagless search API unavailable")
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    if args.preflight:
        print(json.dumps({
            "experiment": "M816", "preflight": "PASS", "engine": "rust",
            "lexicon_path": str(Path(lexicon.path).resolve()),
            "macondo_helper": str(MACONDO_HELPER), "macondo_data": str(MACONDO_DATA),
            "search_calls": 0, "games_played": 0, "official_seeds_reserved": False,
            "cloud_transfer": False,
        }, sort_keys=True))
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    write_once(FREEZE, source_freeze())
    positions, capture_meta = seedless_capture(lexicon)
    write_once(POSITIONS, {"experiment": "M816", "capture": capture_meta, "positions": positions})
    if len(positions) != TARGET:
        write_once(RESULTS, {
            "experiment": "M816", "status": "FEASIBILITY_SHORTFALL",
            "positions_captured": len(positions), "required": TARGET,
            "capture": capture_meta, "evaluation_started": False,
        })
        return 2

    rows = []
    for index, item in enumerate(positions):
        state = item["state"]
        before = Game.from_dict(copy.deepcopy(state), lexicon)
        if before.bag or not TOTAL_TILES_BAND[0] <= len(before.racks[0]) + len(before.racks[1]) <= TOTAL_TILES_BAND[1]:
            raise RuntimeError("captured position escaped frozen bag/tile eligibility")
        control = run_agent(state, lexicon, index=index, treatment=False)
        treatment = run_agent(state, lexicon, index=index, treatment=True)
        macondo = run_macondo(state, lexicon, index=index)
        row = {
            "index": index,
            "seed": item["seed"],
            "turn_index": item["turn_index"],
            "descriptor": item["descriptor"],
            "control": control,
            "treatment": treatment,
            "macondo": macondo,
            "control_agrees": control["action"] == macondo["action"],
            "treatment_agrees": treatment["action"] == macondo["action"],
        }
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")
        print(json.dumps({"evaluated": index + 1, "control_agrees": row["control_agrees"], "treatment_agrees": row["treatment_agrees"], "macondo_wall_ms": macondo["wall_ms"]}, sort_keys=True), flush=True)
    summary = {
        "experiment": "M816",
        "status": "COMPLETE_DIAGNOSTIC",
        "positions": len(rows),
        "control_agreements": sum(r["control_agrees"] for r in rows),
        "treatment_agreements": sum(r["treatment_agrees"] for r in rows),
        "treatment_minus_control_agreements": sum(r["treatment_agrees"] for r in rows) - sum(r["control_agrees"] for r in rows),
        "treatment_fallbacks": sum(bool(r["treatment"]["diagnostics"]["fallback"]) for r in rows),
        "rows": rows,
        "interpretation_limit": "eight fresh diagnostic states; Macondo SIMMING endgame policy is not a proven exact oracle or general-strength outcome",
        "official_seeds_reserved": False,
        "cloud_transfer": False,
    }
    write_once(RESULTS, summary)
    print(json.dumps({key: summary[key] for key in ("status", "positions", "control_agreements", "treatment_agreements", "treatment_minus_control_agreements", "treatment_fallbacks")}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
