"""M1391: quantify bagless W/D/L labels corrected by bounded exact proofs."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_solve_endgame_outcome_bounded, native_topk_static_equity  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1391_bagless_label_quality_preregistration.md"
FREEZE = EXP / "M1391_source_freeze.json"
PROGRESS = EXP / "M1391_game_progress.jsonl"
RESULT = EXP / "M1391_results.json"
START_SEED = 139100101
GAMES = 100
PROOF_BUDGET_MS = 100
MAX_RACK_TILES = 10
BOOTSTRAP_SEED = 139110001
LEX = None


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def static_selfplay(seed: int) -> dict:
    rng = random.Random(seed ^ 0x4D31313231)
    game = Game.new(LEX, seed=seed)
    style = (seed - START_SEED) % 3
    prefix = []
    root = None
    root_proof = None
    exact_cpu = 0.0
    while not game.over and len(game.history) < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            k = (2, 4, 8)[style]
            pool = ranked[:min(k, len(ranked))]
            if style == 0:
                move = pool[0][1]
            else:
                move = rng.choices([m for _, m in pool],
                    weights=[1.0 / (i + 1) ** (0.65 + 0.25 * style)
                             for i in range(len(pool))], k=1)[0]
        elif exchanges:
            move = exchanges[rng.randrange(len(exchanges))]
        else:
            move = pass_move()
        actor = game.turn
        game.apply(move)
        if not game.over:
            margin = game.scores[actor] - game.scores[1 - actor]
            prefix.append((actor, margin))
        if root is None and not game.over and not game.bag:
            root = game.copy() if hasattr(game, "copy") else Game.from_dict(game.to_dict(), LEX)
            combined = sum(map(len, game.racks))
            if combined <= MAX_RACK_TILES:
                root_player = root.turn
                cpu0, wall0 = time.process_time(), time.perf_counter()
                category, _move, complete, nodes, native_ms = native_solve_endgame_outcome_bounded(
                    root, time_budget_ms=PROOF_BUDGET_MS,
                    root_player=root_player, max_rack_tiles=MAX_RACK_TILES)
                exact_cpu = time.process_time() - cpu0
                root_proof = {"eligible": True, "complete": bool(complete),
                    "category": category if complete else None, "nodes": int(nodes),
                    "native_ms": float(native_ms), "host_wall_ms": (time.perf_counter() - wall0) * 1000,
                    "root_player": int(root_player), "rack_tiles": int(combined)}
            else:
                root_proof = {"eligible": False, "complete": False, "category": None,
                              "rack_tiles": int(combined)}
    if not game.over:
        raise RuntimeError(f"M1391 game {seed} exceeded 180 plies")
    # Independently settle the recorded final game from move scores and rack adjustment.
    settled = [sum(int(h["score"]) for h in game.history if int(h["player"]) == p)
               for p in (0, 1)]
    adjustment = game.adjustment or {}
    mode = adjustment.get("mode")
    if mode == "wespa_double":
        settled[int(adjustment["player"])] += int(adjustment["amount"])
    elif mode == "transfer":
        p = int(adjustment["player"])
        settled[p] += int(adjustment["amount"])
        settled[1-p] -= int(adjustment["amount"])
    elif mode == "six_zeros":
        settled = [settled[p] - int(adjustment["deducted"][p]) for p in (0, 1)]
    elif mode is not None:
        raise RuntimeError(f"unexpected settlement mode: {mode}")
    settlement_verified = settled == [int(x) for x in game.scores]
    if not settlement_verified:
        raise RuntimeError(f"independent static final settlement mismatch for {seed}")
    if root is None:
        return {"seed": seed, "style": style, "has_bag_empty_state": False,
                "eligible": False, "complete": False, "settlement_verified": True,
                "prefix_rows": len(prefix), "exact_cpu_seconds": exact_cpu}
    if not root_proof or not root_proof["eligible"] or not root_proof["complete"]:
        return {"seed": seed, "style": style, "has_bag_empty_state": True,
                "eligible": bool(root_proof and root_proof["eligible"]), "complete": False,
                "proof": root_proof, "settlement_verified": True,
                "prefix_rows": len(prefix), "exact_cpu_seconds": exact_cpu}

    root_player = int(root_proof["root_player"])
    exact_category = int(root_proof["category"])
    old_root_category = 1 if game.scores[root_player] > game.scores[1-root_player] else (
        0 if game.scores[root_player] == game.scores[1-root_player] else -1)
    overall_flips = close_flips = close_count = row_flips = 0
    for actor, margin in prefix:
        old = 1 if game.scores[actor] > game.scores[1-actor] else (
            0 if game.scores[actor] == game.scores[1-actor] else -1)
        corrected = exact_category if actor == root_player else -exact_category
        row_flips += int(old != corrected)
        if abs(margin) <= 20:
            close_count += 1
            close_flips += int(old != corrected)
    overall_flips = row_flips
    return {"seed": seed, "style": style, "has_bag_empty_state": True,
            "eligible": True, "complete": True, "exact_category": exact_category,
            "static_root_category": old_root_category,
            "game_outcome_flipped": old_root_category != exact_category,
            "prefix_rows": len(prefix), "prefix_flips": row_flips,
            "close_margin_rows": close_count, "close_margin_flips": close_flips,
            "proof": root_proof, "settlement_verified": True,
            "exact_cpu_seconds": exact_cpu}


def freeze():
    if FREEZE.exists() or PROGRESS.exists() or RESULT.exists():
        raise FileExistsError("M1391 artifacts already exist")
    import scrabble_native
    paths = [PREREG, Path(__file__), ROOT / "mitsake/scripts/m1122_leaf_selfplay.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_engine/game.py", ROOT / "mitsake/scrabble_engine/moves.py",
             ROOT / "mitsake/scrabble_engine/tiles.py",
             ROOT / "mitsake/scrabble_native/src/endgame.rs",
             ROOT / "mitsake/scrabble_native/src/lib.rs", default_lexicon_path(),
             Path(scrabble_native.__file__)]
    FREEZE.write_text(json.dumps({"experiment": "M1391", "seed_start": START_SEED,
        "games": GAMES, "proof_budget_ms": PROOF_BUDGET_MS,
        "files": {str(p.relative_to(ROOT)): sha(p) for p in paths}}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": "source_frozen", "seed_start": START_SEED, "games": GAMES,
                      "proof_budget_ms": PROOF_BUDGET_MS}, indent=2))


def run():
    if not FREEZE.exists() or RESULT.exists():
        raise RuntimeError("M1391 requires a frozen source and a fresh result path")
    freeze_record = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in freeze_record["files"].items():
        if sha(ROOT / rel) != expected:
            raise RuntimeError(f"M1391 frozen input changed: {rel}")
    global LEX
    LEX = Lexicon(default_lexicon_path().read_text(encoding="utf-8").splitlines(),
                  name="NWL23", path=default_lexicon_path())
    if not PROGRESS.exists():
        PROGRESS.write_text("", encoding="utf-8")
    done = set()
    rows = []
    with PROGRESS.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            done.add(int(row["seed"]))
            rows.append(row)
    process_cpu0, process_wall0 = time.process_time(), time.perf_counter()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as out:
        for seed in range(START_SEED, START_SEED + GAMES):
            if seed in done:
                continue
            row = static_selfplay(seed)
            out.write(json.dumps(row, separators=(",", ":")) + "\n")
            out.flush()
            rows.append(row)
            if len(rows) % 5 == 0:
                print(json.dumps({"completed_games": len(rows),
                    "eligible": sum(bool(r.get("eligible")) for r in rows),
                    "proofs": sum(bool(r.get("complete")) for r in rows)}), flush=True)
    eligible = [r for r in rows if r.get("eligible")]
    complete = [r for r in rows if r.get("complete")]
    close = [r for r in complete if int(r["close_margin_rows"]) > 0]
    per_game_close = np.asarray([r["close_margin_flips"] / r["close_margin_rows"] for r in close], dtype=np.float64)
    if len(per_game_close):
        rng = np.random.default_rng(BOOTSTRAP_SEED)
        boot = rng.choice(per_game_close, size=(20000, len(per_game_close)), replace=True).mean(axis=1)
        close_ci = [float(x) for x in np.percentile(boot, [2.5, 97.5])]
        close_rate = float(per_game_close.mean())
    else:
        close_ci, close_rate = [None, None], None
    close_rows = sum(int(r.get("close_margin_rows", 0)) for r in complete)
    close_flips = sum(int(r.get("close_margin_flips", 0)) for r in complete)
    prefix_rows = sum(int(r.get("prefix_rows", 0)) for r in complete)
    prefix_flips = sum(int(r.get("prefix_flips", 0)) for r in complete)
    coverage = len(complete) / len(eligible) if eligible else 0.0
    advance = bool(len(eligible) >= 50 and len(complete) >= 20 and close_rate is not None
        and close_rate >= 0.10 and close_ci[0] is not None and close_ci[0] > 0.0 and coverage >= 0.20)
    result = {"experiment": "M1391", "stage": "bagless_label_screen_complete",
        "seed_start": START_SEED, "games": len(rows), "eligible_bag_empty_states": len(eligible),
        "unfinished_bag_empty_states": sum(bool(r.get("has_bag_empty_state")) for r in rows),
        "bag_empty_states_over_solver_rack_limit": sum(bool(r.get("has_bag_empty_state")) and not bool(r.get("eligible")) for r in rows),
        "completed_exact_proofs": len(complete), "proof_coverage": coverage,
        "static_game_outcome_flips": sum(bool(r.get("game_outcome_flipped")) for r in complete),
        "prefix_label_flips": prefix_flips, "prefix_label_rows": prefix_rows,
        "close_margin_label_flips": close_flips, "close_margin_label_rows": close_rows,
        "close_margin_flip_rate_game_equal": close_rate, "close_margin_flip_ci95": close_ci,
        "median_native_proof_ms": float(np.median([r["proof"]["native_ms"] for r in complete])) if complete else None,
        "p95_native_proof_ms": float(np.percentile([r["proof"]["native_ms"] for r in complete], 95)) if complete else None,
        "p95_host_proof_ms": float(np.percentile([r["proof"]["host_wall_ms"] for r in complete], 95)) if complete else None,
        "proof_nodes_total": sum(int(r["proof"]["nodes"]) for r in complete),
        "unresolved_eligible": len(eligible) - len(complete),
        "manual_settlement_verified_games": sum(bool(r.get("settlement_verified")) for r in rows),
        "process_cpu_seconds": float(time.process_time() - process_cpu0),
        "process_wall_seconds": float(time.perf_counter() - process_wall0),
        "preregistration_sha256": sha(PREREG), "source_freeze_sha256": sha(FREEZE),
        "progress_sha256": sha(PROGRESS), "bootstrap_seed": BOOTSTRAP_SEED,
        "advance": advance}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("freeze", "run"), required=True)
    args = parser.parse_args()
    freeze() if args.stage == "freeze" else run()
