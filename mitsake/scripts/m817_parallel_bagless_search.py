"""M817: local paired timing/parity run for parallel bagless horizon search."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

import scrabble_native
from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
OUT = VAULT / "external_runs" / "M817"
PREREG = VAULT / "experiments" / "M-817_parallel_bagless_search_preregistration.md"
POSITIONS = VAULT / "external_runs" / "M816" / "m816_positions.json"
FREEZE = OUT / "m817_source_freeze.json"
RESULTS = OUT / "m817_parallel_bagless_search_results.json"
PROGRESS = OUT / "m817_progress.jsonl"
DECISION_MS = 6000.0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M817 artifact: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def source_freeze() -> dict:
    paths = [
        PREREG,
        Path(__file__).resolve(),
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        Path(scrabble_native.__file__).resolve(),
        POSITIONS,
        Path(default_lexicon_path()).resolve(),
    ]
    files = []
    for path in paths:
        if not path.is_file():
            raise RuntimeError(f"required M817 input missing: {path}")
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = str(path)
        files.append({"path": label, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {
        "experiment": "M817",
        "frozen_before_timing": True,
        "files": files,
        "fixture_experiment": "M816",
        "workers": {"control": 1, "treatment": 4},
        "decision_cap_ms": DECISION_MS,
        "positions": 8,
        "scope": "local diagnostic/performance fixtures only; no new seeds, matches, Macondo invocation, or cloud transfer",
    }


def canonical(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        "exchange": list(move.exchange),
    }


def evaluate(state: dict, lexicon, *, index: int, workers: int) -> dict:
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
        bagless_horizon_endgame=True,
        bagless_horizon_workers=workers,
    )
    wall_start, cpu_start = time.perf_counter(), time.process_time()
    move = agent.choose(view)
    wall_ms = 1000.0 * (time.perf_counter() - wall_start)
    cpu_ms = 1000.0 * (time.process_time() - cpu_start)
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


def geometric_mean(values: list[float]) -> float:
    if not values or any(value <= 0 for value in values):
        return float("nan")
    return math.exp(sum(math.log(value) for value in values) / len(values))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    api = "evaluate_bounded_peg_endgame_root_candidates_parallel_broad_screen"
    if not PREREG.is_file() or not rust_engine_enabled() or not hasattr(scrabble_native, api):
        raise SystemExit("M817 preregistration, Rust engine, or parallel native API missing")
    if any(path.exists() for path in (FREEZE, RESULTS, PROGRESS)):
        raise SystemExit("refusing to overwrite M817 artifacts")
    if not POSITIONS.is_file():
        raise SystemExit(f"M816 development positions missing: {POSITIONS}")
    fixture_payload = json.loads(POSITIONS.read_text(encoding="utf-8"))
    positions = fixture_payload.get("positions", [])
    if len(positions) != 8:
        raise SystemExit(f"expected exactly eight frozen M816 positions, got {len(positions)}")
    lexicon = get_cached_lexicon(default_lexicon_path())
    if args.preflight:
        print(json.dumps({
            "experiment": "M817", "preflight": "PASS", "engine": "rust",
            "positions": len(positions), "search_calls": 0, "games_played": 0,
            "official_seeds_reserved": False, "cloud_transfer": False,
        }, sort_keys=True))
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    write_once(FREEZE, source_freeze())
    rows = []
    for index, item in enumerate(positions):
        state = item["state"]
        game = Game.from_dict(copy.deepcopy(state), lexicon)
        if game.bag or not 7 <= len(game.racks[0]) + len(game.racks[1]) <= 10:
            raise RuntimeError("M816 fixture escaped frozen bag/tile eligibility")
        arms = (4, 1) if index % 2 == 0 else (1, 4)
        observed = {}
        for workers in arms:
            observed[workers] = evaluate(state, lexicon, index=index, workers=workers)
        control, treatment = observed[1], observed[4]
        row = {
            "index": index,
            "fixture_seed": item["seed"],
            "turn_index": item["turn_index"],
            "order": list(arms),
            "control_workers_1": control,
            "treatment_workers_4": treatment,
            "action_parity": control["action"] == treatment["action"],
            "depth_parity": control["diagnostics"]["completed_depth"] == treatment["diagnostics"]["completed_depth"],
        }
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
        print(json.dumps({
            "position": index,
            "action_parity": row["action_parity"],
            "depths": [control["diagnostics"]["completed_depth"], treatment["diagnostics"]["completed_depth"]],
            "wall_ms": [round(control["wall_ms"], 2), round(treatment["wall_ms"], 2)],
        }, sort_keys=True), flush=True)

    ratios = [r["treatment_workers_4"]["wall_ms"] / r["control_workers_1"]["wall_ms"] for r in rows]
    cpu_ratios = [r["treatment_workers_4"]["process_cpu_ms"] / r["control_workers_1"]["process_cpu_ms"] for r in rows]
    summary = {
        "experiment": "M817",
        "status": "COMPLETE_PERFORMANCE_DIAGNOSTIC",
        "positions": len(rows),
        "action_parity_count": sum(r["action_parity"] for r in rows),
        "depth_parity_count": sum(r["depth_parity"] for r in rows),
        "wall_ratio_median": statistics.median(ratios),
        "wall_ratio_max": max(ratios),
        "cpu_ratio_geometric_mean": geometric_mean(cpu_ratios),
        "cpu_ratio_max": max(cpu_ratios),
        "wall_gate_pass": statistics.median(ratios) <= 0.75,
        "cpu_gate_pass": geometric_mean(cpu_ratios) <= 1.35,
        "correctness_gate_pass": all(r["action_parity"] and r["depth_parity"] for r in rows),
        "rows": rows,
        "interpretation_limit": "eight M816 development fixtures; performance diagnostic only, not strength confirmation",
        "official_seeds_reserved": False,
        "cloud_transfer": False,
    }
    write_once(RESULTS, summary)
    print(json.dumps({key: summary[key] for key in (
        "status", "action_parity_count", "depth_parity_count", "wall_ratio_median",
        "wall_ratio_max", "cpu_ratio_geometric_mean", "wall_gate_pass", "cpu_gate_pass",
    )}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
