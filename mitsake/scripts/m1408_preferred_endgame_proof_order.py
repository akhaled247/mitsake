"""M1408: test preferred-production-move ordering for bounded endgame proofs."""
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

PREREG = EXP / "M1408_production_pv_endgame_order_preregistration.md"
FREEZE = EXP / "M1408_source_freeze.json"
SMOKE = EXP / "M1408_smoke.json"
PROGRESS = EXP / "M1408_progress.jsonl"
RESULT = EXP / "M1408_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 140810001, 300, 140819999, 100
CAP_MS, RACK_LIMIT, DECISION_MS = 100, 14, 2_000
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
        raise FileExistsError("M1408 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1407_production_endgame_choice_proof.py",
        ROOT / "mitsake/scrabble_native/src/endgame.rs", ROOT / "mitsake/scrabble_native/src/lib.rs",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_engine/agents.py",
        Path(scrabble_native.__file__), default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1408", "seed_start": START, "games": GAMES,
        "smoke_start": SMOKE_START, "smoke_count": SMOKE_COUNT,
        "cap_ms": CAP_MS, "rack_limit": RACK_LIMIT, "production_decision_ms": DECISION_MS,
        "files": {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path): sha(path)
                   for path in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in record["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1408 frozen file changed: {rel}")


def evaluate(seed: int) -> dict:
    game, rack_tiles = game_source.first_root(seed)
    if game is None or not (7 <= rack_tiles <= RACK_LIMIT):
        return {"seed": seed, "eligible": False, "has_bag_empty_root": game is not None,
                "combined_rack_tiles": rack_tiles}
    move, decision_ms = game_source.choose_production(game, seed)
    if decision_ms > DECISION_MS + 50:
        raise RuntimeError(f"production choice exceeded cap tolerance: {decision_ms:.3f}ms")
    order = ("preferred", "ordinary") if seed % 2 else ("ordinary", "preferred")
    proof = {}
    for name in order:
        started = time.perf_counter()
        if name == "preferred":
            category, chosen, complete, nodes, native_ms = native_solve_endgame_outcome_bounded(
                game, time_budget_ms=CAP_MS, root_player=game.turn,
                max_rack_tiles=RACK_LIMIT, root_order=2, preferred_move=move)
        else:
            category, chosen, complete, nodes, native_ms = native_solve_endgame_outcome_bounded(
                game, time_budget_ms=CAP_MS, root_player=game.turn,
                max_rack_tiles=RACK_LIMIT, root_order=2)
        proof[name] = {"complete": bool(complete), "category": int(category) if complete else None,
            "nodes": int(nodes), "native_ms": float(native_ms),
            "host_wall_ms": (time.perf_counter() - started) * 1000.0,
            "legal_fallback": chosen is not None}
        if native_ms > CAP_MS * 1.1:
            raise RuntimeError(f"{name} solver exceeded cap tolerance: {native_ms:.3f}ms")
    shared = proof["ordinary"]["complete"] and proof["preferred"]["complete"]
    mismatch = bool(shared and proof["ordinary"]["category"] != proof["preferred"]["category"])
    return {"seed": seed, "eligible": True, "combined_rack_tiles": rack_tiles,
        "production_decision_ms": decision_ms, "order": list(order), "ordinary": proof["ordinary"],
        "preferred": proof["preferred"], "category_mismatch": mismatch}


def smoke() -> None:
    verify_freeze(); initialize()
    chosen = None
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        game, tiles = game_source.first_root(seed)
        if game is not None and 7 <= tiles <= RACK_LIMIT:
            chosen = seed
            break
    if chosen is None:
        raise RuntimeError("M1408 smoke sequence has no eligible bagless root")
    row = evaluate(chosen)
    if not row["eligible"] or row["category_mismatch"]:
        raise RuntimeError("M1408 smoke activation/category parity failed")
    if not all(row[name]["legal_fallback"] for name in ("ordinary", "preferred")):
        raise RuntimeError("M1408 solver did not return legal action/fallback")
    SMOKE.write_text(json.dumps({"experiment": "M1408", "stage": "smoke_passed",
        "smoke_seed": chosen, "combined_rack_tiles": row["combined_rack_tiles"],
        "decision_ms": row["production_decision_ms"],
        "ordinary_complete": row["ordinary"]["complete"],
        "preferred_complete": row["preferred"]["complete"],
        "category_mismatch": row["category_mismatch"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def run() -> None:
    verify_freeze(); initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1408 smoke has not passed")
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
                ordinary = sum(bool(row.get("ordinary", {}).get("complete")) for row in rows)
                preferred = sum(bool(row.get("preferred", {}).get("complete")) for row in rows)
                mismatches = sum(bool(row.get("category_mismatch")) for row in rows)
                print(json.dumps({"completed_games": len(rows), "ordinary_complete": ordinary,
                    "preferred_complete": preferred, "category_mismatches": mismatches}), flush=True)
    eligible = [row for row in rows if row.get("eligible")]
    ordinary = sum(row["ordinary"]["complete"] for row in eligible)
    preferred = sum(row["preferred"]["complete"] for row in eligible)
    both = [row for row in eligible if row["ordinary"]["complete"] and row["preferred"]["complete"]]
    mismatches = sum(bool(row["category_mismatch"]) for row in both)
    ordinary_rate = ordinary / len(eligible) if eligible else 0.0
    preferred_rate = preferred / len(eligible) if eligible else 0.0
    result = {"experiment": "M1408", "stage": "preferred_order_screen_complete",
        "games": len(rows), "eligible_roots": len(eligible),
        "ordinary_complete": ordinary, "preferred_complete": preferred,
        "ordinary_completion_rate": ordinary_rate, "preferred_completion_rate": preferred_rate,
        "paired_completion_delta": preferred_rate - ordinary_rate,
        "both_complete": len(both), "category_mismatches": mismatches,
        "ordinary_median_ms": float(np.median([row["ordinary"]["native_ms"] for row in eligible])) if eligible else None,
        "preferred_median_ms": float(np.median([row["preferred"]["native_ms"] for row in eligible])) if eligible else None,
        "production_decision_median_ms": float(np.median([row["production_decision_ms"] for row in eligible])) if eligible else None,
        "production_decision_p95_ms": float(np.percentile([row["production_decision_ms"] for row in eligible], 95)) if eligible else None,
        "cap_violations": sum(row["ordinary"]["native_ms"] > 110 or row["preferred"]["native_ms"] > 110
                               or row["production_decision_ms"] > DECISION_MS + 50 for row in eligible),
        "advance": bool(len(eligible) >= 20 and preferred_rate - ordinary_rate >= .10 and mismatches == 0),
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
