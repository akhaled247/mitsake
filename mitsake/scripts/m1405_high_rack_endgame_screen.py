"""M1405: bounded exact proof feasibility for 11–14 combined rack tiles."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
import m1404_dfpn_endgame_completion as solver  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_topk_static_equity  # noqa: E402

PREREG = EXP / "M1405_high_rack_endgame_preregistration.md"
FREEZE = EXP / "M1405_source_freeze.json"
SMOKE = EXP / "M1405_smoke.json"
PROGRESS = EXP / "M1405_progress.jsonl"
RESULT = EXP / "M1405_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 140510001, 300, 140519999, 100
LEX = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_bagless_rack_tiles(seed: int) -> int | None:
    rng = random.Random(seed ^ 0x4D31313231)
    game = Game.new(LEX, seed=seed)
    style = (seed - START) % 3
    while not game.over and len(game.history) < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            pool = ranked[:min((2, 4, 8)[style], len(ranked))]
            move = pool[0][1] if style == 0 else rng.choices(
                [m for _, m in pool],
                weights=[1.0 / (i + 1) ** (0.65 + 0.25 * style) for i in range(len(pool))], k=1)[0]
        else:
            move = exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
        game.apply(move)
        if not game.over and not game.bag:
            return len(game.racks[0]) + len(game.racks[1])
    return None


def freeze() -> None:
    if any(path.exists() for path in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1405 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
             ROOT / "mitsake/scripts/m1404_dfpn_endgame_completion.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_native/src/endgame.rs",
             ROOT / "ai-vault-scrabble/AI_Vault/experiments/M1404_source_freeze03.json",
             Path(scrabble_native.__file__), default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1405", "seed_start": START, "games": GAMES,
        "smoke_seed_start": SMOKE_START, "smoke_seed_count": SMOKE_COUNT,
        "cap_ms": 100, "rack_limit": 14, "dfpn_node_limit": 100_000,
        "files": {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path): sha(path)
                   for path in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in freeze["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1405 frozen file changed: {rel}")


def initialize() -> None:
    global LEX
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                  name="NWL23", path=default_lexicon_path())
    solver.LEX = LEX
    solver.START = START
    solver.RACK_LIMIT = 14
    solver.CAP_MS = 100
    solver.NODE_LIMIT = 100_000


def smoke() -> None:
    verify_freeze(); initialize()
    chosen = None
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        tiles = first_bagless_rack_tiles(seed)
        if tiles is not None and 11 <= tiles <= 14:
            chosen = (seed, tiles, seed - SMOKE_START + 1)
            break
    if chosen is None:
        raise RuntimeError("M1405 smoke sequence had no 11–14-tile bagless state")
    seed, tiles, scanned = chosen
    row = solver.one(seed)
    if not row.get("eligible") or int(row["rack_tiles"]) != tiles:
        raise RuntimeError("M1405 smoke replay mismatch")
    if not all(row[m]["legal_fallback"] for m in ("ab", "dfpn")):
        raise RuntimeError("M1405 solver did not return legal move/fallback")
    if row["ab"]["elapsed_ms"] > 110 or row["dfpn"]["elapsed_ms"] > 110:
        raise RuntimeError("M1405 smoke cap tolerance exceeded")
    if row["ab"]["complete"] and row["dfpn"]["complete"] and row["ab"]["category"] != row["dfpn"]["category"]:
        raise RuntimeError("M1405 smoke category disagreement")
    SMOKE.write_text(json.dumps({"experiment": "M1405", "stage": "smoke_passed",
        "smoke_seed": seed, "games_scanned": scanned, "rack_tiles": tiles,
        "ab_complete": row["ab"]["complete"], "dfpn_complete": row["dfpn"]["complete"],
        "category_agreement": not (row["ab"]["complete"] and row["dfpn"]["complete"])
            or row["ab"]["category"] == row["dfpn"]["category"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def run() -> None:
    verify_freeze(); initialize()
    smoke_record = json.loads(SMOKE.read_text(encoding="utf-8-sig"))
    if smoke_record.get("stage") != "smoke_passed":
        raise RuntimeError("M1405 smoke has not passed")
    if RESULT.exists():
        raise FileExistsError(RESULT)
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()] if PROGRESS.exists() else []
    done = {int(row["seed"]) for row in rows}
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for seed in range(START, START + GAMES):
            if seed in done:
                continue
            row = solver.one(seed)
            out.write(json.dumps(row, separators=(",", ":")) + "\n"); out.flush()
            rows.append(row)
            if len(rows) % 10 == 0:
                high = [x for x in rows if x.get("eligible") and 11 <= x["rack_tiles"] <= 14]
                print(json.dumps({"completed": len(rows), "high_rack": len(high),
                    "ab_proofs": sum(x["ab"]["complete"] for x in high),
                    "dfpn_proofs": sum(x["dfpn"]["complete"] for x in high)}), flush=True)
    high = [row for row in rows if row.get("eligible") and 11 <= row["rack_tiles"] <= 14]
    low = [row for row in rows if row.get("eligible") and row["rack_tiles"] <= 10]
    shared = [row for row in high if row["ab"]["complete"] and row["dfpn"]["complete"]]
    disagreements = sum(row["ab"]["category"] != row["dfpn"]["category"] for row in shared)
    completed = {m: sum(row[m]["complete"] for row in high) for m in ("ab", "dfpn")}
    enough = len(high) >= 20 and sum(completed.values()) >= 20 and disagreements == 0
    result = {"experiment": "M1405", "stage": "high_rack_proof_screen_complete",
        "games": len(rows), "high_rack_11_14": len(high), "low_rack_1_10": len(low),
        "over_14_or_no_bagless_state": len(rows) - len(high) - len(low),
        "high_rack_completed": completed,
        "high_rack_completion_rate": {m: completed[m] / len(high) if high else 0 for m in completed},
        "high_rack_shared_complete": len(shared), "high_rack_category_disagreements": disagreements,
        "high_rack_median_ms": {m: sorted(row[m]["elapsed_ms"] for row in high if row[m]["complete"])[
            len([row for row in high if row[m]["complete"]]) // 2] if any(row[m]["complete"] for row in high) else None
            for m in ("ab", "dfpn")},
        "low_rack_completed": {m: sum(row[m]["complete"] for row in low) for m in ("ab", "dfpn")},
        "cap_violations": sum(row[m]["elapsed_ms"] > 110 for row in high for m in ("ab", "dfpn")),
        "advance_to_separate_label_screen": enough,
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
