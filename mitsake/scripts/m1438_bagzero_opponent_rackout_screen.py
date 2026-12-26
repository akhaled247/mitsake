"""M1438: outcome-blind public bag-zero immediate opponent-rackout screen."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_list_plays,
    native_prove_endgame_outcome_bounded,
    native_solve_endgame_outcome_bounded,
)
from scrabble_engine.tiles import Tile  # noqa: E402

PREREG = EXP / "M1438_bagzero_opponent_rackout_preregistration.md"
TURN_PATH = EXP / "M1372_main.turns.jsonl"
PANEL_PATH = EXP / "M1372_main.panel.json"
FREEZE = EXP / "M1438_source_freeze_v2.json"
SMOKE_OUT = EXP / "M1438_smoke_v2.json"
MAIN_OUT = EXP / "M1438_results_v2.json"
SMOKE_N, MAIN_N, PROOF_MS, MAX_TILES = 3, 160, 100, 14


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_paths() -> list[Path]:
    import scrabble_native

    return [
        PREREG, Path(__file__), TURN_PATH, PANEL_PATH, default_lexicon_path(),
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        Path(scrabble_native.__file__),
    ]


def freeze() -> None:
    data = {
        "experiment": "M1438",
        "stage": "frozen_before_smoke",
        "git_head": __import__("subprocess").check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "sample": {"smoke_roots": SMOKE_N, "main_roots": MAIN_N,
                   "one_root_per_pairing_cluster": True},
        "root_proof_cap_ms": PROOF_MS,
        "max_combined_rack_tiles": MAX_TILES,
        "sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                   for p in frozen_paths()},
    }
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "files": len(data["sha256"]),
                      "git_head": data["git_head"]}, indent=2))


def verify_freeze() -> None:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    expected = frozen["sha256"]
    actual = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
              for p in frozen_paths()}
    if actual != expected:
        raise RuntimeError("M1438 frozen input/source hash mismatch")


def roots() -> list[dict]:
    panel = json.loads(PANEL_PATH.read_text(encoding="utf-8-sig"))
    cluster = {int(x["index"]): int(x["pairing_key"]) for x in panel["games_detail"]}
    best: dict[int, tuple[str, dict]] = {}
    with TURN_PATH.open(encoding="utf-8-sig") as f:
        for line in f:
            row = json.loads(line)
            if row.get("agent_id") != "search" or int(row.get("bag_count_before", -1)) != 0:
                continue
            idx = int(row["game_index"])
            pairing = cluster[idx]
            key = f"M1438|root|{pairing}|{int(row['seed'])}|{idx}|{int(row['turn_index'])}"
            priority = hashlib.sha256(key.encode()).hexdigest()
            if pairing not in best or priority < best[pairing][0]:
                best[pairing] = (priority, row)
    selected = sorted(best.values(), key=lambda x: x[0])
    if len(selected) < SMOKE_N + MAIN_N:
        raise RuntimeError(f"only {len(selected)} independent bag-zero clusters available")
    return [row for _, row in selected[: SMOKE_N + MAIN_N]]


def make_board(tokens: list[list[str | None]]):
    from scrabble_engine.board import Board

    board = Board()
    for rr, row in enumerate(tokens):
        for cc, token in enumerate(row):
            if token is not None:
                text = str(token)
                board.place(rr, cc, Tile(text.upper(), text.islower()))
    return board


def clone(game: Game, lex: Lexicon) -> Game:
    return Game.from_dict(game.to_dict(), lex)


def public_game(row: dict, lex: Lexicon) -> tuple[Game, object]:
    view = row["public_view_before"]
    if int(view["bag_count"]) != 0 or int(row["bag_count_before"]) != 0:
        raise RuntimeError("selected root is not bag-empty")
    player = int(view["player"])
    rack = [Tile(str(x).upper(), str(x) == "?") for x in view["rack"]]
    unseen: list[Tile] = []
    for token, count in sorted(view["unseen"].items()):
        unseen.extend(Tile(str(token).upper(), str(token) == "?") for _ in range(int(count)))
    if len(unseen) != int(view["opponent_rack_size"]):
        raise RuntimeError("bag-zero unseen inventory does not equal opponent rack size")
    game = Game(lex, seed=int(row["seed"]),
                endgame_mode=str(view.get("endgame_mode", "wespa_double")))
    game.board = make_board(view["board"])
    game.racks = [[], []]
    game.racks[player] = rack
    game.racks[1 - player] = unseen
    game.bag = []
    game.scores = [int(x) for x in view["scores"]]
    game.turn = player
    game.consecutive_zeros = int(view.get("consecutive_zeros", 0))
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.assert_tile_invariant()
    if player != int(row["player"]):
        raise RuntimeError("logged player and public actor disagree")
    return game, view


def logged_move(game: Game, row: dict, lex: Lexicon):
    kind = str(row["move_kind"])
    if kind == "pass":
        return pass_move()
    if kind != "play":
        raise RuntimeError(f"unexpected bag-zero move kind: {kind}")
    found = [m for m in native_list_plays(game.board, game.racks[game.turn], lex)
             if notation(game.board, m) == row["move_notation"]]
    if len(found) != 1:
        raise RuntimeError("logged production action failed unique public replay")
    return found[0]


def immediate_winning_opponent_rackout(game: Game, move, expected_turn_score: int, lex: Lexicon) -> tuple[bool, bool]:
    after = clone(game, lex)
    after.apply(move)
    actual_turn_score = after.scores[game.turn] - game.scores[game.turn]
    if actual_turn_score != expected_turn_score:
        raise RuntimeError("logged turn score differs from public-state replay including settlement")
    if after.over:
        return False, True
    opponent = after.turn
    rack_size = len(after.racks[opponent])
    for reply in native_list_plays(after.board, after.racks[opponent], lex):
        if len(reply.placements) != rack_size:
            continue
        terminal = clone(after, lex)
        terminal.apply(reply)
        if terminal.over and terminal.scores[opponent] > terminal.scores[game.turn]:
            return True, False
    return False, False


def inspect_root(row: dict, lex: Lexicon) -> dict:
    game, _ = public_game(row, lex)
    move = logged_move(game, row, lex)
    combined = sum(len(r) for r in game.racks)
    start = time.perf_counter()
    threat, own_terminal = immediate_winning_opponent_rackout(
        game, move, int(row["move_score"]), lex
    )
    detect_ms = (time.perf_counter() - start) * 1000
    rec = {"seed": int(row["seed"]), "game_index": int(row["game_index"]),
           "turn_index": int(row["turn_index"]), "combined_rack_tiles": combined,
           "production_action_terminal": own_terminal, "opponent_win_certificate": threat,
           "detection_ms": detect_ms, "root_proof_complete": False,
           "fixed_action_proof_complete": False, "rescue_proven": False,
           "root_proof_ms": 0.0, "fixed_action_proof_ms": 0.0,
           "proof_nodes": 0}
    if not threat or combined > MAX_TILES:
        return rec
    started = time.perf_counter()
    category, best, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
        game, time_budget_ms=PROOF_MS, root_player=game.turn, max_rack_tiles=MAX_TILES
    )
    rec["root_proof_ms"] = float(elapsed)
    rec["proof_nodes"] = int(nodes)
    rec["root_proof_complete"] = bool(complete)
    if not complete or best is None:
        return rec
    rec["root_category"] = int(category)
    if int(category) < 0:
        return rec
    child = clone(game, lex)
    child.apply(best)
    if child.over:
        fixed_category = 1 if child.scores[game.turn] > child.scores[1 - game.turn] else (
            0 if child.scores[game.turn] == child.scores[1 - game.turn] else -1
        )
        fixed_complete, fixed_ms = True, 0.0
    else:
        fixed, fixed_nodes, fixed_complete, fixed_ms = native_prove_endgame_outcome_bounded(
            child, root_player=game.turn, time_budget_ms=PROOF_MS, max_rack_tiles=MAX_TILES
        )
        rec["proof_nodes"] += int(fixed_nodes)
        fixed_category = int(fixed) if fixed_complete else None
    rec["fixed_action_proof_complete"] = bool(fixed_complete)
    rec["fixed_action_proof_ms"] = float(fixed_ms)
    rec["rescue_proven"] = bool(fixed_complete and fixed_category is not None and fixed_category >= 0)
    if fixed_complete and fixed_category != int(category):
        raise RuntimeError("root and returned fixed-action proof categories disagree")
    rec["proof_wall_ms"] = float((time.perf_counter() - started) * 1000)
    return rec


def run(stage: str) -> None:
    verify_freeze()
    rows = roots()
    if stage == "smoke":
        chosen = rows[:SMOKE_N]
        out = SMOKE_OUT
    else:
        chosen = rows[SMOKE_N:]
        out = MAIN_OUT
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    records = []
    for i, row in enumerate(chosen, 1):
        rec = inspect_root(row, lex)
        records.append(rec)
        print(json.dumps({"stage": stage, "done": i, "total": len(chosen),
                          "threat": rec["opponent_win_certificate"],
                          "rescued": rec["rescue_proven"]}), flush=True)
    out.write_text(json.dumps({"experiment": "M1438", "stage": stage,
                               "records": records}, indent=2) + "\n", encoding="utf-8")
    if stage == "smoke":
        print(f"wrote {out}", flush=True)
        return
    by_band: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        n = r["combined_rack_tiles"]
        by_band["<=6" if n <= 6 else "7-14" if n <= 14 else ">14"].append(r)
    summary = {
        "experiment": "M1438",
        "stage": "main_complete",
        "roots": len(records),
        "independent_pairing_clusters": len({r["seed"] for r in records}),
        "threats": sum(bool(r["opponent_win_certificate"]) for r in records),
        "threat_rate": statistics.mean(bool(r["opponent_win_certificate"]) for r in records),
        "root_proofs_attempted": sum(bool(r["opponent_win_certificate"]) and r["combined_rack_tiles"] <= MAX_TILES for r in records),
        "root_proofs_complete": sum(bool(r["root_proof_complete"]) for r in records),
        "fixed_action_proofs_complete": sum(bool(r["fixed_action_proof_complete"]) for r in records),
        "strict_nonloss_rescues": sum(bool(r["rescue_proven"]) for r in records),
        "bands": {k: {"roots": len(v),
                      "threats": sum(bool(r["opponent_win_certificate"]) for r in v),
                      "root_proofs_complete": sum(bool(r["root_proof_complete"]) for r in v),
                      "rescues": sum(bool(r["rescue_proven"]) for r in v)}
                  for k, v in sorted(by_band.items())},
        "mean_detection_ms": statistics.mean(r["detection_ms"] for r in records),
        "input_sha256": {p.name: sha(p) for p in (TURN_PATH, PANEL_PATH)},
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
        "records": records,
    }
    MAIN_OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--freeze", action="store_true")
    group.add_argument("--smoke", action="store_true")
    group.add_argument("--main", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        freeze()
    else:
        run("smoke" if args.smoke else "main")


if __name__ == "__main__":
    main()
