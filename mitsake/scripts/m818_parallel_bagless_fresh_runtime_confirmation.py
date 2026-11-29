"""M818: fresh local runtime confirmation for the M817 bagless PVS route."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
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
from scrabble_engine.moves import generate_plays

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
OUT = VAULT / "external_runs" / "M818"
PREREG = VAULT / "experiments" / "M-818_parallel_bagless_fresh_runtime_confirmation_preregistration.md"
FREEZE = OUT / "m818_source_freeze.json"
POSITIONS = OUT / "m818_positions.json"
RESULTS = OUT / "m818_parallel_bagless_fresh_runtime_results.json"
PROGRESS = OUT / "m818_progress.jsonl"
MANIFEST = OUT / "m818_artifact_manifest.json"
SEEDS = tuple(range(8180101, 8180121))
TARGET = 8
CAPTURE_CAP_S = 300.0
DECISION_MS = 6000.0
TILE_BAND = (7, 10)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M818 artifact: {path}")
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


def capture_positions(lexicon) -> tuple[list[dict], dict]:
    started = time.monotonic()
    captured: list[dict] = []
    attempts: list[dict] = []
    greedy = GreedyAgent()
    for seed in SEEDS:
        if len(captured) >= TARGET or time.monotonic() - started >= CAPTURE_CAP_S:
            break
        game = Game.new(lexicon, seed=seed)
        capture_turn = None
        for turn in range(160):
            if game.over:
                break
            combined = len(game.racks[0]) + len(game.racks[1])
            if not game.bag and TILE_BAND[0] <= combined <= TILE_BAND[1]:
                state = game.to_dict()
                captured.append({
                    "seed": seed,
                    "turn_index": turn,
                    "state": state,
                    "descriptor": {
                        "bag_count": 0,
                        "rack_sizes": [len(r) for r in game.racks],
                        "total_rack_tiles": combined,
                        "board_tiles": game.board.tile_count(),
                        "legal_root_plays": len(generate_plays(game.board, game.racks[game.turn], lexicon)),
                    },
                })
                capture_turn = turn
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
        attempts.append({"seed": seed, "captured": capture_turn is not None, "turn_index": capture_turn})
        print(json.dumps({"capture_seed": seed, "captured": capture_turn is not None, "positions": len(captured)}, sort_keys=True), flush=True)
    return captured, {
        "elapsed_seconds": time.monotonic() - started,
        "attempted_seeds": [a["seed"] for a in attempts],
        "attempts": attempts,
        "target": TARGET,
        "target_met": len(captured) == TARGET,
        "tile_band": list(TILE_BAND),
        "capture_cap_seconds": CAPTURE_CAP_S,
    }


def source_freeze() -> dict:
    paths = [
        PREREG,
        Path(__file__).resolve(),
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "lexicon.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        Path(scrabble_native.__file__).resolve(),
        Path(default_lexicon_path()).resolve(),
        POSITIONS,
    ]
    records = []
    for path in paths:
        if not path.is_file():
            raise RuntimeError(f"required M818 input missing: {path}")
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = str(path)
        records.append({"path": label, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {
        "experiment": "M818",
        "frozen_before_timing": True,
        "files": records,
        "seeds": list(SEEDS),
        "positions": TARGET,
        "decision_cap_ms": DECISION_MS,
        "arms": {"control_workers": 1, "treatment_workers": 4},
        "scope": "local legal-state performance confirmation only; no Macondo, external transfer, or official seeds",
    }


def evaluate(state: dict, lexicon, *, index: int, workers: int) -> dict:
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=81810000 + index,
        candidates=12,
        trials=16,
        exact_endgame_tile_threshold=6,
        rollout_depth=2,
        rollout_depth_ms_cap=DECISION_MS,
        candidate_pool="equity_score_union",
        bagless_horizon_endgame=True,
        bagless_horizon_workers=workers,
    )
    wall0, cpu0 = time.perf_counter(), time.process_time()
    move = agent.choose(view)
    wall_ms = 1000.0 * (time.perf_counter() - wall0)
    cpu_ms = 1000.0 * (time.process_time() - cpu0)
    if move is None:
        raise RuntimeError("Mitsake returned no move")
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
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


def gmean(values: list[float]) -> float:
    if not values or any(value <= 0 for value in values):
        return float("nan")
    return math.exp(sum(math.log(value) for value in values) / len(values))


def artifact_manifest() -> dict:
    paths = [PREREG, FREEZE, POSITIONS, RESULTS, PROGRESS, Path(__file__).resolve()]
    records = []
    for path in paths:
        if path.is_file():
            records.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {"experiment": "M818", "files": records, "frozen_after_run": True}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    api = "evaluate_bounded_peg_endgame_root_candidates_parallel_broad_screen"
    if not PREREG.is_file() or not rust_engine_enabled() or not hasattr(scrabble_native, api):
        raise SystemExit("M818 preregistration, Rust engine, or parallel native API missing")
    if any(path.exists() for path in (FREEZE, POSITIONS, RESULTS, PROGRESS, MANIFEST)):
        raise SystemExit("refusing to overwrite M818 artifacts")
    lexicon = get_cached_lexicon(default_lexicon_path())
    if args.preflight:
        print(json.dumps({
            "experiment": "M818", "preflight": "PASS", "engine": "rust",
            "local_seed_count": len(SEEDS), "search_calls": 0,
            "games_played": 0, "official_seeds_reserved": False,
            "cloud_transfer": False,
        }, sort_keys=True))
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    positions, capture = capture_positions(lexicon)
    write_once(POSITIONS, {"experiment": "M818", "capture": capture, "positions": positions})
    write_once(FREEZE, source_freeze())
    if len(positions) != TARGET:
        write_once(RESULTS, {
            "experiment": "M818", "status": "FEASIBILITY_SHORTFALL",
            "positions_captured": len(positions), "required": TARGET,
            "capture": capture, "timing_started": False,
        })
        write_once(MANIFEST, artifact_manifest())
        print(json.dumps({"experiment": "M818", "status": "FEASIBILITY_SHORTFALL", "positions": len(positions)}, sort_keys=True))
        return 2

    rows = []
    for index, item in enumerate(positions):
        state = item["state"]
        game = Game.from_dict(copy.deepcopy(state), lexicon)
        total = len(game.racks[0]) + len(game.racks[1])
        if game.bag or not TILE_BAND[0] <= total <= TILE_BAND[1]:
            raise RuntimeError("captured M818 position escaped bag/tile eligibility")
        order = (4, 1) if index % 2 == 0 else (1, 4)
        arms = {workers: evaluate(state, lexicon, index=index, workers=workers) for workers in order}
        control, treatment = arms[1], arms[4]
        row = {
            "index": index,
            "seed": item["seed"],
            "turn_index": item["turn_index"],
            "descriptor": item["descriptor"],
            "order": list(order),
            "control_workers_1": control,
            "treatment_workers_4": treatment,
            "action_parity": control["action"] == treatment["action"],
        }
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
        print(json.dumps({
            "position": index,
            "action_parity": row["action_parity"],
            "depth": [control["diagnostics"]["completed_depth"], treatment["diagnostics"]["completed_depth"]],
            "wall_ms": [round(control["wall_ms"], 2), round(treatment["wall_ms"], 2)],
        }, sort_keys=True), flush=True)

    wall_ratios = [r["treatment_workers_4"]["wall_ms"] / r["control_workers_1"]["wall_ms"] for r in rows]
    cpu_ratios = [r["treatment_workers_4"]["process_cpu_ms"] / r["control_workers_1"]["process_cpu_ms"] for r in rows]
    summary = {
        "experiment": "M818",
        "status": "COMPLETE_FRESH_RUNTIME_CONFIRMATION",
        "positions": len(rows),
        "action_parity_count": sum(r["action_parity"] for r in rows),
        "median_wall_ratio": statistics.median(wall_ratios),
        "max_wall_ratio": max(wall_ratios),
        "geometric_cpu_ratio": gmean(cpu_ratios),
        "max_cpu_ratio": max(cpu_ratios),
        "wall_gate_pass": statistics.median(wall_ratios) <= 0.75,
        "cpu_gate_pass": gmean(cpu_ratios) <= 1.35,
        "all_actions_legal_and_invariant": all(
            r["control_workers_1"]["legal_and_invariant"] and r["treatment_workers_4"]["legal_and_invariant"]
            for r in rows
        ),
        "rows": rows,
        "interpretation_limit": "fresh eight-state bagless runtime stratum only; no strategic strength or game-total time inference",
        "official_seeds_reserved": False,
        "cloud_transfer": False,
        "macondo_invocations": 0,
    }
    write_once(RESULTS, summary)
    write_once(MANIFEST, artifact_manifest())
    print(json.dumps({key: summary[key] for key in (
        "status", "action_parity_count", "median_wall_ratio", "max_wall_ratio",
        "geometric_cpu_ratio", "wall_gate_pass", "cpu_gate_pass",
    )}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
