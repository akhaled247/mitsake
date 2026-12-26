"""M1409: compare two complete native W/D/L root ordering modes."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
import m1407_production_endgame_choice_proof as game_source  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.native_bridge import native_solve_endgame_outcome_bounded  # noqa: E402

PREREG = EXP / "M1409_score_vs_rackout_endgame_order_preregistration.md"
FREEZE = EXP / "M1409_source_freeze.json"
SMOKE = EXP / "M1409_smoke.json"
PROGRESS = EXP / "M1409_progress.jsonl"
RESULT = EXP / "M1409_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 140910001, 300, 140919999, 100
CAP_MS, RACK_LIMIT = 100, 14
LEX = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def initialize() -> None:
    global LEX
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                  name="NWL23", path=default_lexicon_path())
    game_source.LEX = LEX
    game_source.START = START


def freeze() -> None:
    if any(path.exists() for path in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1409 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1407_production_endgame_choice_proof.py",
        ROOT / "mitsake/scrabble_native/src/endgame.rs", ROOT / "mitsake/scrabble_native/src/lib.rs",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", Path(scrabble_native.__file__),
        default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1409", "seed_start": START, "games": GAMES,
        "smoke_start": SMOKE_START, "smoke_count": SMOKE_COUNT,
        "solver_ms": CAP_MS, "rack_limit": RACK_LIMIT, "baseline_order": 2, "candidate_order": 1,
        "files": {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path): sha(path)
                   for path in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in record["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1409 frozen file changed: {rel}")


def evaluate(seed: int) -> dict:
    game, tiles = game_source.first_root(seed)
    if game is None or not (7 <= tiles <= RACK_LIMIT):
        return {"seed": seed, "eligible": False, "has_bag_empty_root": game is not None,
                "combined_rack_tiles": tiles}
    order = ("score", "rackout") if seed % 2 else ("rackout", "score")
    proofs = {}
    for name in order:
        mode = 1 if name == "score" else 2
        started = time.perf_counter()
        category, move, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
            game, time_budget_ms=CAP_MS, root_player=game.turn,
            max_rack_tiles=RACK_LIMIT, root_order=mode)
        proofs[name] = {"complete": bool(complete), "category": int(category) if complete else None,
            "nodes": int(nodes), "native_ms": float(elapsed),
            "host_wall_ms": (time.perf_counter() - started) * 1000, "legal_fallback": move is not None}
        if elapsed > CAP_MS * 1.1:
            raise RuntimeError(f"mode {mode} exceeded cap tolerance: {elapsed:.3f}ms")
    shared = proofs["score"]["complete"] and proofs["rackout"]["complete"]
    mismatch = bool(shared and proofs["score"]["category"] != proofs["rackout"]["category"])
    return {"seed": seed, "eligible": True, "combined_rack_tiles": tiles,
        "order": list(order), "score": proofs["score"], "rackout": proofs["rackout"],
        "category_mismatch": mismatch}


def smoke() -> None:
    verify_freeze(); initialize()
    chosen = None
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        game, tiles = game_source.first_root(seed)
        if game is not None and 7 <= tiles <= RACK_LIMIT:
            chosen = seed
            break
    if chosen is None:
        raise RuntimeError("M1409 smoke sequence has no eligible bagless root")
    row = evaluate(chosen)
    if not row["eligible"] or row["category_mismatch"]:
        raise RuntimeError("M1409 smoke category parity failed")
    if not all(row[mode]["legal_fallback"] for mode in ("score", "rackout")):
        raise RuntimeError("M1409 solver returned no legal fallback")
    SMOKE.write_text(json.dumps({"experiment": "M1409", "stage": "smoke_passed",
        "smoke_seed": chosen, "combined_rack_tiles": row["combined_rack_tiles"],
        "score_complete": row["score"]["complete"], "rackout_complete": row["rackout"]["complete"],
        "category_mismatch": row["category_mismatch"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def run() -> None:
    verify_freeze(); initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1409 smoke has not passed")
    if RESULT.exists():
        raise FileExistsError(RESULT)
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()] if PROGRESS.exists() else []
    done = {int(row["seed"]) for row in rows}
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
        for seed in range(START, START + GAMES):
            if seed in done:
                continue
            row = evaluate(seed)
            stream.write(json.dumps(row, separators=(",", ":")) + "\n"); stream.flush()
            rows.append(row)
            if len(rows) % 10 == 0:
                print(json.dumps({"completed_games": len(rows),
                    "score_complete": sum(bool(x.get("score", {}).get("complete")) for x in rows),
                    "rackout_complete": sum(bool(x.get("rackout", {}).get("complete")) for x in rows)}), flush=True)
    eligible = [row for row in rows if row.get("eligible")]
    score = sum(row["score"]["complete"] for row in eligible)
    rackout = sum(row["rackout"]["complete"] for row in eligible)
    both = [row for row in eligible if row["score"]["complete"] and row["rackout"]["complete"]]
    mismatch = sum(bool(row["category_mismatch"]) for row in both)
    score_rate = score / len(eligible) if eligible else 0.0
    rackout_rate = rackout / len(eligible) if eligible else 0.0
    result = {"experiment": "M1409", "stage": "root_order_screen_complete",
        "games": len(rows), "eligible_roots": len(eligible), "score_order_complete": score,
        "rackout_order_complete": rackout, "score_order_completion_rate": score_rate,
        "rackout_order_completion_rate": rackout_rate,
        "score_minus_rackout_completion_delta": score_rate - rackout_rate,
        "both_complete": len(both), "category_mismatches": mismatch,
        "score_order_median_ms": float(np.median([r["score"]["native_ms"] for r in eligible])) if eligible else None,
        "rackout_order_median_ms": float(np.median([r["rackout"]["native_ms"] for r in eligible])) if eligible else None,
        "cap_violations": sum(r["score"]["native_ms"] > 110 or r["rackout"]["native_ms"] > 110 for r in eligible),
        "advance": bool(len(eligible) >= 20 and score_rate - rackout_rate >= .10 and mismatch == 0),
        "seed_start": START, "process_wall_seconds": time.perf_counter() - t0,
        "process_cpu_seconds": time.process_time() - c0, "progress_sha256": sha(PROGRESS),
        "source_freeze_sha256": sha(FREEZE), "preregistration_sha256": sha(PREREG), "smoke_sha256": sha(SMOKE)}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--stage", choices=("freeze", "smoke", "run"), required=True)
    stage = parser.parse_args().stage
    if stage == "freeze": freeze()
    elif stage == "smoke": smoke()
    else: run()
