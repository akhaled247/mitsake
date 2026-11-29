"""M826: fresh local diagnostic of conservation-aware bagless greedy leaves."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import statistics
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
from scrabble_engine.search_stats import SearchStats

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
OUT = VAULT / "external_runs" / "M826"
PREREG = VAULT / "experiments" / "M-826_positive_stuck_bagless_action_diagnostic_preregistration.md"
FREEZE = OUT / "m826_source_freeze.json"
POSITIONS = OUT / "m826_positions.json"
RESULTS = OUT / "m826_bagless_candidate_support_results.json"
PROGRESS = OUT / "m826_progress.jsonl"
TRACE = OUT / "m826_macondo_trace.jsonl"
MANIFEST = OUT / "m826_artifact_manifest.json"
SEEDS = tuple(range(8260101, 8260201))
TARGET = 8
CAPTURE_CAP_S = 300.0
TOTAL_CAP_S = 600.0
TILE_BAND = (7, 10)
DECISION_MS = 6000.0
MACONDO_DECISION_S = 15.0
MACONDO_OUTER_S = 20.0
HELPER = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO_DATA = ROOT / ".tools" / "macondo-v0.13.9"
MACONDO_KWG = MACONDO_DATA / "data" / "lexica" / "gaddag" / "NWL23.kwg"
MACONDO_KLV = MACONDO_DATA / "data" / "lexica" / "gaddag" / "NWL23.klv2"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M826 artifact: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def canonical(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        "exchange": list(move.exchange),
    }


def root_opponent_stuck_score(game: Game, lexicon) -> tuple[int, int]:
    opponent = 1 - game.turn
    plays = generate_plays(game.board, game.racks[opponent], lexicon)
    playable = {
        placement.letter
        for play in plays
        for placement in play.placements
        if not placement.is_blank
    }
    total = sum(tile.value for tile in game.racks[opponent])
    stuck = sum(
        tile.value for tile in game.racks[opponent]
        if tile.value > 0 and tile.letter not in playable
    )
    return stuck, total


def capture_positions(lexicon, *, deadline: float) -> tuple[list[dict], dict]:
    started = time.monotonic()
    positions: list[dict] = []
    attempts: list[dict] = []
    greedy = GreedyAgent()
    for seed in SEEDS:
        if len(positions) >= TARGET or time.monotonic() - started >= CAPTURE_CAP_S or time.monotonic() >= deadline:
            break
        game = Game.new(lexicon, seed=seed)
        captured = False
        capture_turn = None
        eligible_band_states = 0
        selected_stuck_scores = None
        for turn in range(160):
            if game.over or time.monotonic() >= deadline:
                break
            total = len(game.racks[0]) + len(game.racks[1])
            if not game.bag and TILE_BAND[0] <= total <= TILE_BAND[1]:
                eligible_band_states += 1
                stuck, opponent_score = root_opponent_stuck_score(game, lexicon)
                if stuck > 0:
                    positions.append({
                        "seed": seed,
                        "turn_index": turn,
                        "band": "bagless-7-to-10-positive-root-stuck-score",
                        "state": game.to_dict(),
                        "descriptor": {
                            "bag_count": 0,
                            "rack_sizes": [len(rack) for rack in game.racks],
                            "total_rack_tiles": total,
                            "board_tiles": game.board.tile_count(),
                            "legal_root_plays": len(generate_plays(game.board, game.racks[game.turn], lexicon)),
                            "root_opponent_stuck_score": stuck,
                            "root_opponent_total_score": opponent_score,
                            "root_opponent_stuck_fraction": stuck / opponent_score if opponent_score else 0.0,
                        },
                    })
                    captured = True
                    capture_turn = turn
                    selected_stuck_scores = [stuck, opponent_score]
                    break
            move = None
            bag_count = len(game.bag)
            if 1 < bag_count <= 20:
                singles = [p for p in generate_plays(game.board, game.racks[game.turn], lexicon) if len(p.placements) == 1]
                if singles:
                    move = max(singles, key=lambda p: (p.score, tuple((x.row, x.col, x.letter, x.is_blank) for x in p.placements)))
            if move is None:
                move = greedy.choose(game.public_view(game.turn))
            game.apply(move)
            game.assert_tile_invariant()
        attempts.append({"seed": seed, "captured": captured, "turn_index": capture_turn,
                         "eligible_band_states": eligible_band_states,
                         "selected_stuck_scores": selected_stuck_scores})
        print(json.dumps({"capture_seed": seed, "captured": captured, "positive_stuck_scores": selected_stuck_scores,
                          "positions": len(positions)}, sort_keys=True), flush=True)
    return positions, {
        "elapsed_seconds": time.monotonic() - started,
        "attempted_seeds": [row["seed"] for row in attempts],
        "attempts": attempts,
        "target": TARGET,
        "target_met": len(positions) == TARGET,
        "tile_band": list(TILE_BAND),
        "selection": "root opponent stuck face score > 0 by exhaustive full-rack legal placements",
        "capture_cap_seconds": CAPTURE_CAP_S,
    }


def source_freeze(positions_path: Path) -> dict:
    paths = [
        PREREG,
        Path(__file__).resolve(),
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "search_stats.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "lexicon.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_cgp.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_client.py",
        ROOT / "mitsake" / "scrabble_engine" / "macondo_move.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        ROOT / "mitsake" / "tests" / "test_m808_bagless_horizon_agent.py",
        ROOT / "mitsake" / "scrabble_native" / "target" / "release" / "scrabble_native.dll",
        Path(scrabble_native.__file__).resolve(),
        Path(default_lexicon_path()).resolve(),
        HELPER,
        MACONDO_KWG,
        MACONDO_KLV,
        positions_path,
    ]
    files = []
    for path in paths:
        if not path.is_file():
            raise RuntimeError(f"required M826 input missing: {path}")
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = str(path)
        files.append({"path": label, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {
        "experiment": "M826",
        "frozen_before_evaluation": True,
        "files": files,
        "seeds": list(SEEDS),
        "decision_cap_ms": DECISION_MS,
        "arms": {"candidates": 24, "control_conservation": False,
                 "treatment_conservation": True, "treatment_fast_scan": True},
        "macondo": {"version": "v0.13.9", "bot": "SIMMING_BOT", "decision_timeout_s": MACONDO_DECISION_S, "outer_timeout_s": MACONDO_OUTER_S},
        "scope": "positive-root-stuck local policy-alignment diagnostic; no full games, official seeds, cloud, or promotion",
    }


def apply_check(state: dict, lexicon, move) -> None:
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()


def run_agent(state: dict, lexicon, *, index: int, conservation: bool) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=82610000 + index,
        candidates=24,
        trials=16,
        exact_endgame_tile_threshold=6,
        rollout_depth=2,
        rollout_depth_ms_cap=DECISION_MS,
        candidate_pool="equity_score_union",
        bagless_horizon_endgame=True,
        bagless_horizon_workers=1,
        bagless_horizon_conservation=conservation,
        bagless_horizon_conservation_fast_scan=conservation,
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
            "candidate_count": stats.bagless_horizon_candidate_count if stats else None,
            "completed_depth": stats.bagless_horizon_completed_depth if stats else 0,
            "nodes": stats.bagless_horizon_nodes if stats else 0,
            "value": stats.bagless_horizon_value if stats else None,
            "fallback": stats.bagless_horizon_fallback if stats else False,
        },
    }


def run_macondo(state: dict, lexicon, *, index: int) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    cgp = game_to_cgp(game, on_turn=game.turn, lexicon="NWL23", hide_opponent_rack=False)
    env_keys = ("MACONDO_BOT_DECISION_TIMEOUT_SEC", "MACONDO_BOT_MASTER_SEED", "MITSAKE_MACONDO_HELPER_TRACE_JSONL")
    old = {key: os.environ.get(key) for key in env_keys}
    os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(MACONDO_DECISION_S)
    os.environ["MACONDO_BOT_MASTER_SEED"] = hashlib.sha256(f"M826:{index}".encode()).hexdigest()
    os.environ["MITSAKE_MACONDO_HELPER_TRACE_JSONL"] = str(TRACE)
    wall0 = time.perf_counter()
    try:
        lines = macondo_bot_play(
            cgp,
            bot_code="SIMMING_BOT",
            cgp_bot_exe=HELPER,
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


def artifact_manifest() -> dict:
    paths = [PREREG, FREEZE, POSITIONS, RESULTS, PROGRESS, TRACE, Path(__file__).resolve()]
    rows = []
    for path in paths:
        if path.is_file():
            rows.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {"experiment": "M826", "files": rows, "generated_after_evaluation": True}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    api = "evaluate_bounded_peg_endgame_root_candidates_broad_screen"
    if not PREREG.is_file() or not rust_engine_enabled() or not hasattr(scrabble_native, api):
        raise SystemExit("M826 preregistration, Rust engine, or serial native API missing")
    if "bagless_horizon_value" not in SearchStats.__dataclass_fields__:
        raise SystemExit("M826 bagless leaf-value telemetry field missing")
    if any(path.exists() for path in (FREEZE, POSITIONS, RESULTS, PROGRESS, TRACE, MANIFEST)):
        raise SystemExit("refusing to overwrite M826 artifacts")
    if not HELPER.is_file() or not MACONDO_KWG.is_file() or not MACONDO_KLV.is_file():
        raise SystemExit("pinned local Macondo helper or NWL23 data missing")
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    if args.preflight:
        for conservation in (False, True):
            SearchAgent(
                candidates=24,
                trials=16,
                exact_endgame_tile_threshold=6,
                rollout_depth=2,
                rollout_depth_ms_cap=DECISION_MS,
                candidate_pool="equity_score_union",
                bagless_horizon_endgame=True,
                bagless_horizon_workers=1,
                bagless_horizon_conservation=conservation,
                bagless_horizon_conservation_fast_scan=conservation,
            )
        print(json.dumps({
            "experiment": "M826", "preflight": "PASS", "engine": "rust",
            "helper": str(HELPER), "positions": TARGET, "search_calls": 0,
            "macondo_calls": 0, "official_seeds_reserved": False,
            "cloud_transfer": False,
        }, sort_keys=True))
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    total_started = time.monotonic()
    total_deadline = total_started + TOTAL_CAP_S
    positions, capture = capture_positions(lexicon, deadline=total_deadline)
    write_once(POSITIONS, {"experiment": "M826", "capture": capture, "positions": positions})
    write_once(FREEZE, source_freeze(POSITIONS))
    if len(positions) != TARGET:
        write_once(RESULTS, {"experiment": "M826", "status": "FEASIBILITY_SHORTFALL", "positions_captured": len(positions), "required": TARGET, "capture": capture, "evaluation_started": False})
        write_once(MANIFEST, artifact_manifest())
        return 2

    rows = []
    failure = None
    for index, item in enumerate(positions):
        try:
            if time.monotonic() >= total_deadline:
                raise TimeoutError("M826 total wall cap reached before state evaluation")
            state = item["state"]
            before = Game.from_dict(copy.deepcopy(state), lexicon)
            if before.bag or not TILE_BAND[0] <= len(before.racks[0]) + len(before.racks[1]) <= TILE_BAND[1]:
                raise RuntimeError("captured state escaped bag/tile eligibility")
            observed_stuck, observed_total = root_opponent_stuck_score(before, lexicon)
            if observed_stuck <= 0 or observed_stuck != item["descriptor"]["root_opponent_stuck_score"] or observed_total != item["descriptor"]["root_opponent_total_score"]:
                raise RuntimeError("captured root positive-stuck selection failed independent replay")
            order = (True, False) if index % 2 == 0 else (False, True)
            arms = {}
            for conservation in order:
                if time.monotonic() >= total_deadline:
                    raise TimeoutError("M826 total wall cap reached before arm")
                arms[conservation] = run_agent(state, lexicon, index=index, conservation=conservation)
            macondo = run_macondo(state, lexicon, index=index)
            row = {
                "index": index,
                "seed": item["seed"],
                "turn_index": item["turn_index"],
                "descriptor": item["descriptor"],
                "order": list(order),
                "control_width24_conservation_off": arms[False],
                "treatment_width24_conservation_on": arms[True],
                "macondo": macondo,
                "control_agrees": arms[False]["action"] == macondo["action"],
                "treatment_agrees": arms[True]["action"] == macondo["action"],
            }
            rows.append(row)
            with PROGRESS.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row, sort_keys=True) + "\n")
            print(json.dumps({
                "position": index,
                "control_agrees": row["control_agrees"],
                "treatment_agrees": row["treatment_agrees"],
                "depth": [arms[False]["diagnostics"]["completed_depth"], arms[True]["diagnostics"]["completed_depth"]],
                "wall_ms": [round(arms[False]["wall_ms"], 2), round(arms[True]["wall_ms"], 2)],
                "macondo_wall_ms": round(macondo["wall_ms"], 2),
            }, sort_keys=True), flush=True)
        except Exception as exc:
            failure = {"position": index, "error": type(exc).__name__, "message": str(exc)}
            with PROGRESS.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"integrity_failure": failure}, sort_keys=True) + "\n")
            break

    integrity_complete = failure is None and len(rows) == TARGET and all(
        r["control_width24_conservation_off"]["legal_and_invariant"]
        and r["treatment_width24_conservation_on"]["legal_and_invariant"]
        and r["macondo"]["legal_and_invariant"]
        for r in rows
    )
    summary = {
        "experiment": "M826",
        "status": "COMPLETE_LOCAL_REFERENCE_DIAGNOSTIC" if integrity_complete else "INTEGRITY_OR_RESOURCE_STOP",
        "integrity_complete": integrity_complete,
        "positions": len(rows),
        "failure": failure,
        "control_agreements": sum(r["control_agrees"] for r in rows) if integrity_complete else None,
        "treatment_agreements": sum(r["treatment_agrees"] for r in rows) if integrity_complete else None,
        "agreement_delta": sum(r["treatment_agrees"] for r in rows) - sum(r["control_agrees"] for r in rows) if integrity_complete else None,
        "median_depth_control": statistics.median([r["control_width24_conservation_off"]["diagnostics"]["completed_depth"] for r in rows]) if integrity_complete else None,
        "median_depth_treatment": statistics.median([r["treatment_width24_conservation_on"]["diagnostics"]["completed_depth"] for r in rows]) if integrity_complete else None,
        "fallbacks_control": sum(r["control_width24_conservation_off"]["diagnostics"]["fallback"] for r in rows) if integrity_complete else None,
        "fallbacks_treatment": sum(r["treatment_width24_conservation_on"]["diagnostics"]["fallback"] for r in rows) if integrity_complete else None,
        "directional_gate_pass": (
            sum(r["treatment_agrees"] for r in rows) - sum(r["control_agrees"] for r in rows) >= 1
            and statistics.median([r["treatment_width24_conservation_on"]["diagnostics"]["completed_depth"] for r in rows])
                >= statistics.median([r["control_width24_conservation_off"]["diagnostics"]["completed_depth"] for r in rows])
            and sum(r["treatment_width24_conservation_on"]["diagnostics"]["fallback"] for r in rows)
                <= sum(r["control_width24_conservation_off"]["diagnostics"]["fallback"] for r in rows)
        ) if integrity_complete else None,
        "rows": rows if integrity_complete else [],
        "quarantined_partial_progress_rows": len(rows) if not integrity_complete else 0,
        "elapsed_seconds": time.monotonic() - total_started,
        "interpretation_limit": "eight local endgame positions and one Macondo policy reference each; not a competitive strength or full-game efficiency result",
        "official_seeds_reserved": False,
        "cloud_transfer": False,
    }
    write_once(RESULTS, summary)
    write_once(MANIFEST, artifact_manifest())
    print(json.dumps({key: summary[key] for key in (
        "status", "positions", "control_agreements", "treatment_agreements",
        "agreement_delta", "median_depth_control", "median_depth_treatment",
        "fallbacks_control", "fallbacks_treatment", "directional_gate_pass",
    )}, sort_keys=True), flush=True)
    return 0 if integrity_complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
