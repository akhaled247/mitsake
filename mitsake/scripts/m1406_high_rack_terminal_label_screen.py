"""M1406: estimate bagless static-label flips on fresh bounded exact proofs."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
import m1391_bagless_label_quality as label  # noqa: E402
import m1405_high_rack_endgame_screen as population  # noqa: E402

PREREG = EXP / "M1406_high_rack_terminal_label_preregistration.md"
FREEZE = EXP / "M1406_source_freeze.json"
SMOKE = EXP / "M1406_smoke.json"
PROGRESS = EXP / "M1406_progress.jsonl"
RESULT = EXP / "M1406_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 140610001, 300, 140619999, 100
PROOF_BUDGET_MS, MAX_RACK_TILES, BOOTSTRAP_SEED = 100, 14, 140610042


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def init() -> None:
    label.START_SEED = START
    label.MAX_RACK_TILES = MAX_RACK_TILES
    label.PROOF_BUDGET_MS = PROOF_BUDGET_MS
    label.BOOTSTRAP_SEED = BOOTSTRAP_SEED
    label.GAMES = GAMES
    label.LEX = population.Lexicon(population.default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                                   name="NWL23", path=population.default_lexicon_path())
    population.LEX = label.LEX
    population.START = START
    population.RACK_LIMIT = MAX_RACK_TILES
    population.CAP_MS = PROOF_BUDGET_MS


def freeze() -> None:
    if any(path.exists() for path in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1406 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1391_bagless_label_quality.py",
        ROOT / "mitsake/scripts/m1405_high_rack_endgame_screen.py",
        ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_native/src/endgame.rs",
        ROOT / "ai-vault-scrabble/AI_Vault/experiments/M1405_source_freeze.json",
        Path(scrabble_native.__file__), population.default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1406", "seed_start": START, "games": GAMES,
        "smoke_start": SMOKE_START, "smoke_count": SMOKE_COUNT,
        "proof_budget_ms": PROOF_BUDGET_MS, "max_rack_tiles": MAX_RACK_TILES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "files": {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path): sha(path)
                   for path in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in record["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1406 frozen input changed: {rel}")


def first_bagless_tiles(seed: int) -> int | None:
    population.START = START
    return population.first_bagless_rack_tiles(seed)


def smoke() -> None:
    verify_freeze(); init()
    chosen = next(((seed, tiles, seed - SMOKE_START + 1)
        for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT)
        if (tiles := first_bagless_tiles(seed)) is not None and tiles <= MAX_RACK_TILES), None)
    if chosen is None:
        raise RuntimeError("M1406 smoke sequence has no eligible bagless state")
    seed, tiles, scanned = chosen
    row = label.static_selfplay(seed)
    if not row.get("has_bag_empty_state") or not row.get("eligible"):
        raise RuntimeError("M1406 smoke replay/eligibility mismatch")
    if not row.get("settlement_verified"):
        raise RuntimeError("M1406 smoke settlement check failed")
    SMOKE.write_text(json.dumps({"experiment": "M1406", "stage": "smoke_passed",
        "smoke_seed": seed, "games_scanned": scanned, "rack_tiles": tiles,
        "eligible": row["eligible"], "proof_complete": row["complete"],
        "settlement_verified": row["settlement_verified"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def bootstrap_mean(values: list[float], seed: int) -> list[float] | None:
    if not values:
        return None
    rng = np.random.default_rng(seed)
    draws = rng.choice(np.asarray(values), size=(20_000, len(values)), replace=True).mean(axis=1)
    return [float(x) for x in np.percentile(draws, [2.5, 97.5])]


def summarize(rows: list[dict]) -> dict:
    eligible = [row for row in rows if row.get("eligible")]
    complete = [row for row in eligible if row.get("complete")]
    close = [row for row in complete if int(row["close_margin_rows"]) > 0]
    per_game_close = [int(row["close_margin_flips"]) / int(row["close_margin_rows"]) for row in close]
    close_ci = bootstrap_mean(per_game_close, BOOTSTRAP_SEED)
    close_rate = float(np.mean(per_game_close)) if per_game_close else None
    coverage = len(complete) / len(eligible) if eligible else 0.0
    advance = bool(len(eligible) >= 50 and len(complete) >= 20 and coverage >= .20
                   and close_rate is not None and close_rate >= .10 and close_ci and close_ci[0] > 0.0)
    return {"eligible": len(eligible), "completed_proofs": len(complete), "proof_coverage": coverage,
        "static_game_outcome_flips": sum(bool(row["game_outcome_flipped"]) for row in complete),
        "prefix_label_flips": sum(int(row["prefix_flips"]) for row in complete),
        "prefix_label_rows": sum(int(row["prefix_rows"]) for row in complete),
        "close_margin_label_flips": sum(int(row["close_margin_flips"]) for row in complete),
        "close_margin_label_rows": sum(int(row["close_margin_rows"]) for row in complete),
        "close_margin_flip_rate_game_equal": close_rate, "close_margin_flip_ci95": close_ci,
        "proof_ms_median": float(np.median([row["proof"]["native_ms"] for row in complete])) if complete else None,
        "proof_ms_p95": float(np.percentile([row["proof"]["native_ms"] for row in complete], 95)) if complete else None,
        "proof_nodes_total": sum(int(row["proof"]["nodes"]) for row in complete),
        "manual_settlement_verified_games": sum(bool(row["settlement_verified"]) for row in rows),
        "advance_to_small_value_head_refit": advance}


def run() -> None:
    verify_freeze(); init()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1406 smoke did not pass")
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()] if PROGRESS.exists() else []
    if RESULT.exists():
        raise FileExistsError(RESULT)
    done = {int(row["seed"]) for row in rows}
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
        for seed in range(START, START + GAMES):
            if seed in done:
                continue
            row = label.static_selfplay(seed)
            stream.write(json.dumps(row, separators=(",", ":")) + "\n"); stream.flush()
            rows.append(row)
            if len(rows) % 10 == 0:
                print(json.dumps({"completed_games": len(rows),
                    "eligible": sum(bool(x.get("eligible")) for x in rows),
                    "proofs": sum(bool(x.get("complete")) for x in rows)}), flush=True)
    result = {"experiment": "M1406", "stage": "fresh_terminal_label_screen_complete",
        **summarize(rows), "seed_start": START, "games": len(rows),
        "process_wall_seconds": time.perf_counter() - t0, "process_cpu_seconds": time.process_time() - c0,
        "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
        "preregistration_sha256": sha(PREREG), "smoke_sha256": sha(SMOKE)}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--stage", choices=("freeze", "smoke", "run"), required=True)
    stage = parser.parse_args().stage
    if stage == "freeze": freeze()
    elif stage == "smoke": smoke()
    else: run()
