"""M1422: measure realized M1373 label flips at provable bag-empty roots."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_solve_endgame_outcome_bounded,
    native_topk_static_equity,
)

PREREG = EXP / "M1422_endgame_label_alignment_preregistration.md"
FREEZE = EXP / "M1422_source_freeze.json"
SMOKE = EXP / "M1422_smoke.json"
PROGRESS = EXP / "M1422_progress.jsonl"
RESULT = EXP / "M1422_results.json"
START, GAMES = 142200001, 200
SMOKE_START, SMOKE_COUNT = 142299999, 100
CAP_MS, MAX_RACK_TILES = 100, 14
LEX = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_root(seed: int, start: int) -> tuple[Game | None, int, random.Random]:
    rng = random.Random(seed ^ 0x4D31313231)
    game = Game.new(LEX, seed=seed)
    style = (seed - start) % 3
    while not game.over and len(game.history) < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            pool = ranked[:min((2, 4, 8)[style], len(ranked))]
            move = pool[0][1] if style == 0 else rng.choices(
                [m for _, m in pool],
                weights=[1.0 / (i + 1) ** (0.65 + .25 * style)
                         for i in range(len(pool))], k=1)[0]
        else:
            move = exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
        game.apply(move)
        if not game.over and not game.bag:
            return game, len(game.racks[0]) + len(game.racks[1]), rng
    return None, 0, rng


def realized_wdl(game: Game, root_player: int) -> int:
    margin = int(game.scores[root_player] - game.scores[1 - root_player])
    return 1 if margin > 0 else 0 if margin == 0 else -1


def evaluate(seed: int, start: int) -> dict:
    game, tiles, rng = first_root(seed, start)
    if game is None:
        return {"seed": seed, "eligible": False, "has_root": False}
    if not (7 <= tiles <= MAX_RACK_TILES):
        return {"seed": seed, "eligible": False, "has_root": True, "root_tiles": tiles}
    root_player = game.turn
    root_margin = int(game.scores[root_player] - game.scores[1 - root_player])
    category, _, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
        game, time_budget_ms=CAP_MS, root_player=root_player,
        max_rack_tiles=MAX_RACK_TILES)
    if float(elapsed) > CAP_MS * 1.1:
        raise RuntimeError(f"native proof exceeded cap tolerance for seed {seed}: {elapsed}ms")
    while not game.over and len(game.history) < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        style = (seed - start) % 3
        if ranked:
            pool = ranked[:min((2, 4, 8)[style], len(ranked))]
            move = pool[0][1] if style == 0 else rng.choices(
                    [m for _, m in pool],
                    weights=[1.0 / (i + 1) ** (0.65 + .25 * style)
                             for i in range(len(pool))], k=1)[0]
        else:
            move = exchanges[0] if exchanges else pass_move()
        game.apply(move)
    if not game.over:
        raise RuntimeError(f"game {seed} exceeded 180-ply cap")
    observed = realized_wdl(game, root_player)
    return {"seed": seed, "eligible": True, "root_tiles": tiles,
            "root_margin": root_margin, "complete": bool(complete),
            "exact_category": int(category) if complete else None,
            "realized_root_wdl": observed, "label_flip": bool(complete and int(category) != observed),
            "nodes": int(nodes), "elapsed_ms": float(elapsed)}


def initialize() -> None:
    global LEX
    path = default_lexicon_path()
    LEX = Lexicon(path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1422 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
             ROOT / "mitsake/scrabble_engine/game.py", ROOT / "mitsake/scrabble_engine/moves.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/endgame.rs",
             Path(scrabble_native.__file__), default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1422", "start": START, "games": GAMES,
        "smoke_start": SMOKE_START, "smoke_count": SMOKE_COUNT, "proof_cap_ms": CAP_MS,
        "max_rack_tiles": MAX_RACK_TILES,
        "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                  for p in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    for rel, expected in json.loads(FREEZE.read_text(encoding="utf-8-sig"))["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1422 frozen source changed: {rel}")


def smoke() -> None:
    verify_freeze(); initialize()
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        game, tiles, _ = first_root(seed, SMOKE_START)
        if game is not None and 7 <= tiles <= MAX_RACK_TILES:
            row = evaluate(seed, SMOKE_START)
            if row["root_tiles"] != tiles:
                raise RuntimeError("smoke root replay mismatch")
            SMOKE.write_text(json.dumps({"experiment": "M1422", "stage": "smoke_passed",
                "seed": seed, "scanned": seed - SMOKE_START + 1, **row}, indent=2) + "\n",
                encoding="utf-8")
            print(SMOKE.read_text(encoding="utf-8")); return
    raise RuntimeError("no eligible 7–14 tile root in smoke range")


def run() -> None:
    verify_freeze(); initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1422 smoke has not passed")
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()] if PROGRESS.exists() else []
    done = {int(row["seed"]) for row in rows}
    start_time = time.perf_counter()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for seed in range(START, START + GAMES):
            if seed in done:
                continue
            row = evaluate(seed, START)
            out.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
            out.flush()
            rows.append(row)
            if len(rows) % 10 == 0:
                eligible = [r for r in rows if r.get("eligible")]
                complete = [r for r in eligible if r["complete"]]
                print(json.dumps({"completed": len(rows), "eligible": len(eligible),
                    "exact": len(complete), "flips": sum(r["label_flip"] for r in complete)}), flush=True)
    eligible = [r for r in rows if r.get("eligible")]
    complete = [r for r in eligible if r["complete"]]
    near = [r for r in complete if abs(r["root_margin"]) <= 20]
    flips = sum(r["label_flip"] for r in complete)
    result = {"experiment": "M1422", "stage": "screen_complete", "games": len(rows),
        "eligible_roots": len(eligible), "proofs_complete": len(complete),
        "proof_coverage": len(complete) / len(eligible) if eligible else None,
        "label_flips": flips, "flip_rate": flips / len(complete) if complete else None,
        "near_margin_roots": len(near), "near_margin_flips": sum(r["label_flip"] for r in near),
        "median_proof_ms": sorted(r["elapsed_ms"] for r in complete)[len(complete)//2] if complete else None,
        "advance_to_registered_training_label_study": len(complete) >= 20 and flips / max(1, len(complete)) >= 0.10,
        "seed_start": START, "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
        "preregistration_sha256": sha(PREREG), "wall_seconds": time.perf_counter() - start_time}
    if RESULT.exists():
        raise FileExistsError(RESULT)
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("freeze", "smoke", "run"))
    stage = parser.parse_args().stage
    {"freeze": freeze, "smoke": smoke, "run": run}[stage]()
