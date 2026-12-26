"""M1407: prove W/D/L value of actual production choices in bag-empty roots."""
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
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_prove_endgame_outcome_bounded,
    native_solve_endgame_outcome_bounded,
    native_topk_static_equity,
)

PREREG = EXP / "M1407_production_endgame_choice_proof_preregistration.md"
FREEZE = EXP / "M1407_source_freeze.json"
SMOKE = EXP / "M1407_smoke.json"
PROGRESS = EXP / "M1407_progress.jsonl"
RESULT = EXP / "M1407_results.json"
START, GAMES, SMOKE_START, SMOKE_COUNT = 140710001, 300, 140719999, 100
SOLVER_MS, MAX_RACK_TILES, DECISION_MS = 100, 14, 2_000
LEX = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clone(game: Game) -> Game:
    return Game.from_dict(game.to_dict(), LEX)


def first_root(seed: int) -> tuple[Game | None, int]:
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
            tiles = len(game.racks[0]) + len(game.racks[1])
            return game, tiles
    return None, 0


def choose_production(game: Game, seed: int) -> tuple[object, float]:
    agent = SearchAgent(seed=seed ^ 0x4D31343037, candidates=6, trials=4,
        rollout_depth=1, exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=float(DECISION_MS), search_decision_deadline_reserve_ms=20.0,
        candidate_pool="equity", reject_score_sacrifice_override=False)
    started = time.perf_counter()
    move = agent.choose(game.public_view(game.turn))
    return move, (time.perf_counter() - started) * 1000.0


def root_proof(game: Game) -> dict:
    category, move, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
        game, time_budget_ms=SOLVER_MS, root_player=game.turn, max_rack_tiles=MAX_RACK_TILES)
    return {"category": int(category) if complete else None, "complete": bool(complete),
        "nodes": int(nodes), "elapsed_ms": float(elapsed), "legal_move": move is not None}


def action_proof(game: Game, move, root_player: int) -> dict:
    child = clone(game)
    child.apply(move)
    if child.over:
        margin = int(child.scores[root_player] - child.scores[1 - root_player])
        return {"category": 1 if margin > 0 else 0 if margin == 0 else -1,
                "complete": True, "nodes": 0, "elapsed_ms": 0.0, "immediate_terminal": True}
    category, nodes, complete, elapsed = native_prove_endgame_outcome_bounded(
        child, root_player=root_player, time_budget_ms=SOLVER_MS, max_rack_tiles=MAX_RACK_TILES)
    return {"category": int(category) if complete else None, "complete": bool(complete),
        "nodes": int(nodes), "elapsed_ms": float(elapsed), "immediate_terminal": False}


def evaluate(seed: int) -> dict:
    game, tiles = first_root(seed)
    if game is None or not (7 <= tiles <= MAX_RACK_TILES):
        return {"seed": seed, "eligible": False, "has_bag_empty_root": game is not None,
                "combined_rack_tiles": tiles}
    player = game.turn
    move, decision_ms = choose_production(game, seed)
    if move is None:
        raise RuntimeError("production SearchAgent returned no move")
    if decision_ms > DECISION_MS + 50.0:
        raise RuntimeError(f"production choice exceeded registered cap tolerance: {decision_ms:.3f}ms")
    if seed % 2:
        baseline = action_proof(game, move, player)
        optimum = root_proof(game)
        order = ["fixed_action", "root"]
    else:
        optimum = root_proof(game)
        baseline = action_proof(game, move, player)
        order = ["root", "fixed_action"]
    if not optimum["legal_move"]:
        raise RuntimeError("exact root proof returned no legal move/fallback")
    contradiction = bool(optimum["complete"] and baseline["complete"]
                         and optimum["category"] < baseline["category"])
    regret = (int(optimum["category"]) - int(baseline["category"])
              if optimum["complete"] and baseline["complete"] else None)
    return {"seed": seed, "eligible": True, "combined_rack_tiles": tiles,
        "production_decision_ms": decision_ms, "proof_order": order,
        "root": optimum, "production_action": baseline,
        "category_regret": regret, "contradiction": contradiction}


def freeze() -> None:
    if any(path.exists() for path in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1407 artifacts already exist")
    import scrabble_native
    paths = [Path(__file__), PREREG, ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
        ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/endgame.rs",
        Path(scrabble_native.__file__), default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1407", "seed_start": START, "games": GAMES,
        "smoke_start": SMOKE_START, "smoke_count": SMOKE_COUNT, "solver_ms": SOLVER_MS,
        "rack_limit": MAX_RACK_TILES, "decision_ms": DECISION_MS,
        "files": {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path): sha(path)
                   for path in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in record["files"].items():
        path = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(path) != expected:
            raise RuntimeError(f"M1407 frozen file changed: {rel}")


def initialize() -> None:
    global LEX
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                  name="NWL23", path=default_lexicon_path())


def smoke() -> None:
    verify_freeze(); initialize()
    chosen = None
    for seed in range(SMOKE_START, SMOKE_START + SMOKE_COUNT):
        game, tiles = first_root(seed)
        if game is not None and 7 <= tiles <= MAX_RACK_TILES:
            chosen = seed, game, tiles, seed - SMOKE_START + 1
            break
    if chosen is None:
        raise RuntimeError("M1407 smoke sequence had no eligible root")
    seed, game, tiles, scanned = chosen
    row = evaluate(seed)
    if not row.get("eligible") or row["combined_rack_tiles"] != tiles:
        raise RuntimeError("M1407 smoke replay did not reproduce eligible root")
    if row["root"]["complete"] and row["production_action"]["complete"] and row["contradiction"]:
        raise RuntimeError("M1407 smoke exact-category contradiction")
    SMOKE.write_text(json.dumps({"experiment": "M1407", "stage": "smoke_passed",
        "smoke_seed": seed, "games_scanned": scanned, "combined_rack_tiles": tiles,
        "decision_ms": row["production_decision_ms"], "root_complete": row["root"]["complete"],
        "action_complete": row["production_action"]["complete"],
        "contradiction": row["contradiction"]}, indent=2) + "\n", encoding="utf-8")
    print(SMOKE.read_text(encoding="utf-8"))


def run() -> None:
    verify_freeze(); initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1407 smoke has not passed")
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
                paired = [item for item in rows if item.get("root", {}).get("complete") and item.get("production_action", {}).get("complete")]
                print(json.dumps({"completed_games": len(rows), "eligible": sum(bool(item.get("eligible")) for item in rows),
                    "paired_proofs": len(paired), "strict_regrets": sum(int(item.get("category_regret") or 0) > 0 for item in paired)}), flush=True)
    eligible = [row for row in rows if row.get("eligible")]
    paired = [row for row in eligible if row["root"]["complete"] and row["production_action"]["complete"]]
    regrets = [int(row["category_regret"]) for row in paired]
    contradictions = sum(bool(row["contradiction"]) for row in paired)
    strict = sum(value > 0 for value in regrets)
    result = {"experiment": "M1407", "stage": "production_choice_proof_screen_complete",
        "games": len(rows), "eligible_roots": len(eligible), "paired_exact_proofs": len(paired),
        "root_solver_complete": sum(row["root"]["complete"] for row in eligible),
        "production_action_proof_complete": sum(row["production_action"]["complete"] for row in eligible),
        "strict_production_category_regrets": strict,
        "equal_categories": sum(value == 0 for value in regrets),
        "category_regret_distribution": {str(value): regrets.count(value) for value in sorted(set(regrets))},
        "contradictions": contradictions,
        "decision_ms_median": float(np.median([row["production_decision_ms"] for row in eligible])) if eligible else None,
        "decision_ms_p95": float(np.percentile([row["production_decision_ms"] for row in eligible], 95)) if eligible else None,
        "decision_cap_violations": sum(row["production_decision_ms"] > DECISION_MS + 50 for row in eligible),
        "advance_to_opt_in_integration_screen": bool(len(paired) >= 20 and strict >= 5 and contradictions == 0
            and all(row["production_decision_ms"] <= DECISION_MS + 50 for row in eligible)),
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
