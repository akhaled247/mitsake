"""M1412: compare low-score-first with production rack-out-first root ordering."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
import m1409_score_vs_rackout_endgame_order as base  # noqa: E402

PREREG = EXP / "M1412_low_score_endgame_order_preregistration.md"
FREEZE = EXP / "M1412_source_freeze.json"
SMOKE = EXP / "M1412_smoke.json"
PROGRESS = EXP / "M1412_progress.jsonl"
RESULT = EXP / "M1412_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 141210001, 300, 141219999, 100
CAP_MS, RACK_LIMIT = 100, 14
base.START, base.GAMES, base.SMOKE_START, base.SMOKE_COUNT = START, GAMES, SMOKE_START, SMOKE_COUNT
base.CAP_MS, base.RACK_LIMIT = CAP_MS, RACK_LIMIT
base.PREREG, base.FREEZE, base.SMOKE = PREREG, FREEZE, SMOKE
base.PROGRESS, base.RESULT = PROGRESS, RESULT
native_ordered = base.native_solve_endgame_outcome_bounded


def candidate_order(game, **kwargs):
    mode = kwargs.pop("root_order")
    return native_ordered(game, root_order=3 if mode == 1 else 2, **kwargs)


base.native_solve_endgame_outcome_bounded = candidate_order


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1412 artifacts already exist")
    import scrabble_native
    files = [Path(__file__), PREREG, Path(base.__file__),
        ROOT / "mitsake/scripts/m1407_production_endgame_choice_proof.py",
        ROOT / "mitsake/scrabble_native/src/endgame.rs", ROOT / "mitsake/scrabble_native/src/lib.rs",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", Path(scrabble_native.__file__),
        base.default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1412", "seed_start": START,
        "games": GAMES, "solver_ms": CAP_MS, "rack_limit": RACK_LIMIT,
        "control_order": 2, "candidate_order": 3,
        "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                  for p in files}}, indent=2) + "\n", encoding="utf-8")


def evaluate(seed: int) -> dict:
    raw = base.evaluate(seed)
    if not raw.get("eligible"):
        return raw
    return {"seed": seed, "eligible": True, "combined_rack_tiles": raw["combined_rack_tiles"],
        "order": raw["order"], "low_score": raw["score"], "rackout": raw["rackout"],
        "category_mismatch": raw["category_mismatch"]}


def smoke() -> None:
    base.verify_freeze(); base.initialize()
    chosen = None
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        game, tiles = base.game_source.first_root(seed)
        if game is not None and 7 <= tiles <= RACK_LIMIT:
            chosen = seed
            break
    if chosen is None:
        raise RuntimeError("M1412 smoke sequence has no eligible root")
    row = evaluate(chosen)
    if row.get("category_mismatch") or not all(row[x]["legal_fallback"] for x in ("low_score", "rackout")):
        raise RuntimeError("M1412 smoke parity or legal fallback failed")
    if max(row[x]["native_ms"] for x in ("low_score", "rackout")) > 110:
        raise RuntimeError("M1412 smoke exceeded proof cap tolerance")
    SMOKE.write_text(json.dumps({"experiment": "M1412", "stage": "smoke_passed",
        "seed": chosen, "combined_rack_tiles": row["combined_rack_tiles"],
        "low_score_complete": row["low_score"]["complete"],
        "rackout_complete": row["rackout"]["complete"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def run() -> None:
    base.verify_freeze(); base.initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1412 smoke has not passed")
    if RESULT.exists():
        raise FileExistsError(RESULT)
    rows = []
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
        for seed in range(START, START + GAMES):
            row = evaluate(seed)
            stream.write(json.dumps(row, separators=(",", ":")) + "\n"); stream.flush()
            rows.append(row)
            if len(rows) % 20 == 0:
                eligible = [r for r in rows if r.get("eligible")]
                print(json.dumps({"completed": len(rows), "eligible": len(eligible),
                    "low_score_complete": sum(r["low_score"]["complete"] for r in eligible),
                    "rackout_complete": sum(r["rackout"]["complete"] for r in eligible)}), flush=True)
    eligible = [r for r in rows if r.get("eligible")]
    low = sum(r["low_score"]["complete"] for r in eligible)
    rack = sum(r["rackout"]["complete"] for r in eligible)
    both = [r for r in eligible if r["low_score"]["complete"] and r["rackout"]["complete"]]
    mismatches = sum(r["category_mismatch"] for r in both)
    lrate = low / len(eligible) if eligible else 0.0
    rrate = rack / len(eligible) if eligible else 0.0
    out = {"experiment": "M1412", "stage": "root_order_screen_complete",
        "games": len(rows), "eligible_roots": len(eligible),
        "low_score_complete": low, "rackout_complete": rack,
        "low_score_completion_rate": lrate, "rackout_completion_rate": rrate,
        "low_score_minus_rackout_delta": lrate - rrate,
        "both_complete": len(both), "category_mismatches": mismatches,
        "cap_violations": sum(r[x]["native_ms"] > 110 for r in eligible for x in ("low_score", "rackout")),
        "advance": bool(len(eligible) >= 20 and lrate - rrate >= .10 and mismatches == 0),
        "seed_start": START, "process_wall_seconds": time.perf_counter() - t0,
        "process_cpu_seconds": time.process_time() - c0,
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
