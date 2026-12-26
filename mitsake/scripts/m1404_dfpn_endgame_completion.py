"""M1404: compare native DFPN and alpha-beta proof completion on fresh bagless roots."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_solve_endgame_outcome_bounded,
    native_solve_endgame_outcome_dfpn_bounded,
    native_topk_static_equity,
)

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1404_dfpn_endgame_completion_preregistration.md"
FREEZE = EXP / "M1404_source_freeze03.json"
SMOKE_RECORD = EXP / "M1404_progress.jsonl"
PROGRESS = EXP / "M1404_main_progress.jsonl"
SMOKE_RESULT = EXP / "M1404_smoke.json"
RESULT = EXP / "M1404_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 140410001, 300, 140419999, 100
CAP_MS, RACK_LIMIT, NODE_LIMIT = 100, 10, 100_000
LEX = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def solve(game: Game, method: str) -> dict:
    if method == "ab":
        category, move, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
            game, time_budget_ms=CAP_MS, root_player=game.turn, max_rack_tiles=RACK_LIMIT)
        return {"complete": bool(complete), "category": int(category) if complete else None,
                "nodes": int(nodes), "elapsed_ms": float(elapsed),
                "legal_fallback": bool(move is not None)}
    result = native_solve_endgame_outcome_dfpn_bounded(
        game, time_budget_ms=CAP_MS, root_player=game.turn,
        max_rack_tiles=RACK_LIMIT, node_limit=NODE_LIMIT)
    return {"complete": bool(result["complete"]),
            "category": int(result["category"]) if result["complete"] else None,
            "nodes": int(result["nodes"]), "elapsed_ms": float(result["elapsed_ms"]),
            "legal_fallback": bool(result["move"] is not None)}


def one(seed: int, smoke: bool = False) -> dict:
    rng = random.Random(seed ^ 0x4D31313231)
    game = Game.new(LEX, seed=seed)
    style = (seed - START) % 3
    root = None
    while not game.over and len(game.history) < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            k = (2, 4, 8)[style]
            pool = ranked[:min(k, len(ranked))]
            move = pool[0][1] if style == 0 else rng.choices(
                [m for _, m in pool],
                weights=[1.0 / (i + 1) ** (0.65 + .25 * style) for i in range(len(pool))], k=1)[0]
        elif exchanges:
            move = exchanges[rng.randrange(len(exchanges))]
        else:
            move = pass_move()
        game.apply(move)
        if root is None and not game.over and not game.bag:
            root = game.copy() if hasattr(game, "copy") else Game.from_dict(game.to_dict(), LEX)
            break
    if root is None:
        return {"seed": seed, "eligible": False, "has_bag_empty_state": False}
    rack_tiles = sum(map(len, root.racks))
    if rack_tiles > RACK_LIMIT:
        return {"seed": seed, "eligible": False, "has_bag_empty_state": True,
                "rack_tiles": rack_tiles}
    order = ("dfpn", "ab") if seed % 2 else ("ab", "dfpn")
    results = {}
    for method in order:
        started = time.perf_counter()
        results[method] = solve(root, method)
        results[method]["host_wall_ms"] = (time.perf_counter() - started) * 1000
        if results[method]["elapsed_ms"] > CAP_MS * 1.1:
            raise RuntimeError(f"{method} exceeded native cap tolerance on seed {seed}")
    if smoke:
        if not all(x["legal_fallback"] for x in results.values()):
            raise RuntimeError("solver did not return a legal move/fallback")
        if all(x["complete"] for x in results.values()) and results["dfpn"]["category"] != results["ab"]["category"]:
            raise RuntimeError("DFPN/alpha-beta category disagreement in smoke")
    return {"seed": seed, "eligible": True, "has_bag_empty_state": True,
            "rack_tiles": rack_tiles, "order": list(order), "dfpn": results["dfpn"], "ab": results["ab"]}


def freeze() -> None:
    if FREEZE.exists() or PROGRESS.exists() or RESULT.exists() or SMOKE_RESULT.exists():
        raise FileExistsError("M1404 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_native/src/endgame.rs",
             SMOKE_RECORD,
             Path(scrabble_native.__file__), default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1404", "seed_start": START, "games": GAMES,
        "smoke_seed_start": SMOKE_START, "smoke_seed_count": SMOKE_COUNT,
        "cap_ms": CAP_MS, "rack_limit": RACK_LIMIT,
        "node_limit": NODE_LIMIT, "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}},
        indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in record["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1404 frozen source changed: {rel}")


def summarize(rows: list[dict]) -> dict:
    eligible = [r for r in rows if r.get("eligible")]
    complete = {m: [r[m] for r in eligible if r[m]["complete"]] for m in ("ab", "dfpn")}
    both = [r for r in eligible if r["ab"]["complete"] and r["dfpn"]["complete"]]
    disagreements = sum(r["ab"]["category"] != r["dfpn"]["category"] for r in both)
    n = len(eligible)
    rates = {m: len(complete[m]) / n if n else 0.0 for m in ("ab", "dfpn")}
    delta = rates["dfpn"] - rates["ab"]
    return {"eligible": n, "states_over_rack_limit": sum(bool(r.get("has_bag_empty_state")) and not r.get("eligible") for r in rows),
        "completed": {m: len(complete[m]) for m in complete}, "completion_rate": rates,
        "paired_completion_delta_dfpn_minus_ab": delta, "both_complete": len(both),
        "category_disagreements": disagreements,
        "median_native_ms": {m: float(np.median([r[m]["elapsed_ms"] for r in complete[m]])) if complete[m] else None for m in complete},
        "p95_native_ms": {m: float(np.percentile([r[m]["elapsed_ms"] for r in complete[m]], 95)) if complete[m] else None for m in complete},
        "median_nodes": {m: float(np.median([r[m]["nodes"] for r in complete[m]])) if complete[m] else None for m in complete},
        "advance": bool(n >= 20 and delta >= .15 and disagreements == 0)}


def run() -> None:
    if RESULT.exists():
        raise FileExistsError(RESULT)
    verify_freeze()
    global LEX
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(), name="NWL23", path=default_lexicon_path())
    if not SMOKE_RESULT.exists() or json.loads(SMOKE_RESULT.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1404 excluded solver smoke must pass before main run")
    if not PROGRESS.exists():
        PROGRESS.write_text("", encoding="utf-8")
    rows = [json.loads(x) for x in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    done = {int(r["seed"]) for r in rows}
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for seed in range(START, START + GAMES):
            if seed in done:
                continue
            row = one(seed)
            out.write(json.dumps(row, separators=(",", ":")) + "\n")
            out.flush()
            rows.append(row)
            if len(rows) % 10 == 0:
                print(json.dumps({"completed": len(rows), "eligible": sum(bool(x.get("eligible")) for x in rows),
                                  "dfpn_complete": sum(bool(x.get("dfpn", {}).get("complete")) for x in rows),
                                  "ab_complete": sum(bool(x.get("ab", {}).get("complete")) for x in rows)}), flush=True)
    result = {"experiment": "M1404", "stage": "paired_completion_screen_complete", **summarize(rows),
        "seed_start": START, "games": len(rows), "process_wall_seconds": time.perf_counter() - t0,
        "process_cpu_seconds": time.process_time() - c0, "progress_sha256": sha(PROGRESS),
        "source_freeze_sha256": sha(FREEZE), "preregistration_sha256": sha(PREREG)}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


def smoke() -> None:
    verify_freeze()
    stored = [json.loads(x) for x in SMOKE_RECORD.read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    if len(stored) != 1:
        raise RuntimeError("M1404 preflight smoke record is malformed")
    smoke_seed, attempted = int(stored[0]["smoke_seed"]), int(stored[0]["smoke_games_scanned"])
    if not SMOKE_START <= smoke_seed < SMOKE_START + SMOKE_COUNT or attempted != smoke_seed - SMOKE_START + 1:
        raise RuntimeError("M1404 smoke seed violates deterministic eligible-state selection")
    row = stored[0]["smoke"]
    if not row.get("eligible") or not row["ab"]["complete"] or not row["dfpn"]["complete"]:
        raise RuntimeError("M1404 preflight smoke did not prove both categories")
    if row["ab"]["category"] != row["dfpn"]["category"] or not all(row[m]["legal_fallback"] for m in ("ab", "dfpn")):
        raise RuntimeError("M1404 preflight smoke category or legal-move parity failed")
    SMOKE_RESULT.write_text(json.dumps({"experiment": "M1404", "stage": "smoke_passed",
        "smoke_seed": smoke_seed, "smoke_games_scanned": attempted,
        "both_complete": True, "category_agreement": row["ab"]["category"] == row["dfpn"]["category"],
        "host_wall_ms": {m: row[m]["host_wall_ms"] for m in ("ab", "dfpn")}}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": "smoke_passed", "smoke_seed": smoke_seed,
                      "smoke_games_scanned": attempted, "eligible": True,
                      "both_complete": row["ab"]["complete"] and row["dfpn"]["complete"],
                      "category_agreement": (not (row["ab"]["complete"] and row["dfpn"]["complete"]) or row["ab"]["category"] == row["dfpn"]["category"])}))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("freeze", "smoke", "run"), required=True)
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    elif args.stage == "smoke":
        smoke()
    else:
        run()
