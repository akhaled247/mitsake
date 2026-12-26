"""M1411: measure exact endgame regret at a larger bounded-proof budget."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
import m1407_production_endgame_choice_proof as base  # noqa: E402

PREREG = EXP / "M1411_endgame_proof_budget_preregistration.md"
FREEZE = EXP / "M1411_source_freeze.json"
SMOKE = EXP / "M1411_smoke.json"
PROGRESS = EXP / "M1411_progress.jsonl"
RESULT = EXP / "M1411_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 141110001, 300, 141119999, 100
SOLVER_MS, RACK_LIMIT, DECISION_MS = 250, 14, 2_000
base.START, base.SOLVER_MS, base.MAX_RACK_TILES = START, SOLVER_MS, RACK_LIMIT
base.DECISION_MS = DECISION_MS


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_paths() -> list[Path]:
    return [Path(__file__), PREREG, Path(base.__file__),
        ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
        ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_engine/native_bridge.py",
        ROOT / "mitsake/scrabble_native/src/endgame.rs", ROOT / "mitsake/scrabble_native/src/lib.rs",
        Path(__import__("scrabble_native").__file__), base.default_lexicon_path()]


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1411 artifacts already exist")
    base.initialize()
    FREEZE.write_text(json.dumps({"experiment": "M1411", "seed_start": START,
        "games": GAMES, "solver_ms": SOLVER_MS, "rack_limit": RACK_LIMIT,
        "decision_ms": DECISION_MS,
        "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                  for p in source_paths()}}, indent=2) + "\n", encoding="utf-8")


def check_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in record["files"].items():
        path = ROOT / relative if not Path(relative).is_absolute() else Path(relative)
        if sha(path) != expected:
            raise RuntimeError(f"M1411 frozen source changed: {relative}")


def evaluate(seed: int) -> dict:
    row = base.evaluate(seed)
    if row.get("eligible"):
        if row["production_decision_ms"] > DECISION_MS + 50:
            raise RuntimeError("M1411 production decision exceeded 2,050 ms")
        if not row["root"]["legal_move"]:
            raise RuntimeError("M1411 root solver lost its legal fallback")
        if max(row["root"]["elapsed_ms"], row["production_action"]["elapsed_ms"]) > 275:
            raise RuntimeError("M1411 bounded proof exceeded 275 ms tolerance")
    return row


def smoke() -> None:
    check_freeze(); base.initialize()
    chosen = None
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        game, tiles = base.first_root(seed)
        if game is not None and 7 <= tiles <= RACK_LIMIT:
            chosen = seed, tiles
            break
    if chosen is None:
        raise RuntimeError("M1411 smoke sequence had no eligible root")
    row = evaluate(chosen[0])
    if not row.get("eligible") or row["combined_rack_tiles"] != chosen[1] or row["contradiction"]:
        raise RuntimeError("M1411 smoke eligibility or category audit failed")
    SMOKE.write_text(json.dumps({"experiment": "M1411", "stage": "smoke_passed",
        "seed": chosen[0], "combined_rack_tiles": chosen[1],
        "root_complete": row["root"]["complete"],
        "action_complete": row["production_action"]["complete"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def run() -> None:
    check_freeze(); base.initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1411 smoke has not passed")
    if RESULT.exists():
        raise FileExistsError(RESULT)
    rows = [json.loads(x) for x in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if x.strip()] if PROGRESS.exists() else []
    done = {int(r["seed"]) for r in rows}
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
        for seed in range(START, START + GAMES):
            if seed in done:
                continue
            row = evaluate(seed)
            stream.write(json.dumps(row, separators=(",", ":")) + "\n"); stream.flush()
            rows.append(row)
            if len(rows) % 20 == 0:
                paired = [r for r in rows if r.get("root", {}).get("complete") and r.get("production_action", {}).get("complete")]
                print(json.dumps({"completed": len(rows), "paired": len(paired),
                    "strict_regrets": sum(int(r.get("category_regret") or 0) > 0 for r in paired)}), flush=True)
    eligible = [r for r in rows if r.get("eligible")]
    paired = [r for r in eligible if r["root"]["complete"] and r["production_action"]["complete"]]
    strict = sum(int(r["category_regret"]) > 0 for r in paired)
    buckets = {}
    for size in range(7, RACK_LIMIT + 1):
        subset = [r for r in eligible if r["combined_rack_tiles"] == size]
        buckets[str(size)] = {"roots": len(subset),
            "root_complete": sum(r["root"]["complete"] for r in subset),
            "action_complete": sum(r["production_action"]["complete"] for r in subset),
            "paired": sum(r["root"]["complete"] and r["production_action"]["complete"] for r in subset),
            "strict_regrets": sum(r.get("category_regret") is not None and r["category_regret"] > 0 for r in subset)}
    contradictions = sum(bool(r["contradiction"]) for r in paired)
    out = {"experiment": "M1411", "stage": "proof_budget_screen_complete",
        "games": len(rows), "eligible_roots": len(eligible), "paired_exact_proofs": len(paired),
        "root_solver_complete": sum(r["root"]["complete"] for r in eligible),
        "production_action_proof_complete": sum(r["production_action"]["complete"] for r in eligible),
        "strict_production_regrets": strict, "equal_categories": sum(r["category_regret"] == 0 for r in paired),
        "contradictions": contradictions, "by_combined_rack_tiles": buckets,
        "production_decision_ms_median": float(np.median([r["production_decision_ms"] for r in eligible])) if eligible else None,
        "production_decision_ms_p95": float(np.percentile([r["production_decision_ms"] for r in eligible], 95)) if eligible else None,
        "cap_violations": sum(r["production_decision_ms"] > DECISION_MS + 50 for r in eligible),
        "advance_to_opt_in_integration_screen": bool(len(paired) >= 20 and strict >= 5 and contradictions == 0
            and all(r["production_decision_ms"] <= DECISION_MS + 50 for r in eligible)),
        "seed_start": START, "solver_ms": SOLVER_MS,
        "process_wall_seconds": time.perf_counter() - t0, "process_cpu_seconds": time.process_time() - c0,
        "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
        "preregistration_sha256": sha(PREREG), "smoke_sha256": sha(SMOKE)}
    RESULT.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("freeze", "smoke", "run"), required=True)
    stage = parser.parse_args().stage
    {"freeze": freeze, "smoke": smoke, "run": run}[stage]()
