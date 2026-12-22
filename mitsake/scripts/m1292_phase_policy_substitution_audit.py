"""Outcome-blind legal replay and clock audit for M1292."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))
from scrabble_engine.endgame import _utility
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, generate_plays, pass_move

RESULT = EXP / "M1292_phase_policy_substitution.json"
SMOKE = EXP / "M1292_phase_policy_substitution_smoke.json"
AUDIT = EXP / "M1292_phase_policy_substitution_audit.json"
SMOKE_AUDIT = EXP / "M1292_phase_policy_substitution_smoke_audit.json"
PHASE_LO, PHASE_HI, DEADLINE = 14, 35, 2050.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(move) -> dict:
    return {"kind": str(move.kind),
            "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
            "exchange": list(move.exchange)}


def deal_hash(game: Game, actor: int) -> str:
    parts = ("".join(t.token() for t in game.racks[actor]),
             "".join(t.token() for t in game.racks[1-actor]),
             "".join(t.token() for t in game.bag))
    return hashlib.sha256("|".join(parts).encode("ascii")).hexdigest()


def audit(smoke: bool = False) -> dict:
    source = SMOKE if smoke else RESULT
    target = SMOKE_AUDIT if smoke else AUDIT
    if target.exists():
        raise SystemExit(f"refusing overwrite {target}")
    payload = json.loads(source.read_text(encoding="utf-8-sig"))
    if payload.get("experiment") != "M1292":
        raise RuntimeError("wrong experiment")
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "nwl23.txt"))
    rows = payload["rows"]
    expected = 2 if smoke else 32
    if len(rows) != expected:
        raise RuntimeError(f"expected {expected} complete games, got {len(rows)}")
    seen = set()
    for row in rows:
        game_index, seed, arm = int(row["game_index"]), int(row["seed"]), row["arm"]
        identity = (arm, game_index)
        if identity in seen or arm not in ("control", "hybrid"):
            raise RuntimeError("duplicate game or unknown arm")
        seen.add(identity)
        game = Game.new(lexicon, seed=seed)
        actor = game_index % 2
        if game_index % 2:
            game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
            game.assert_tile_invariant()
        if actor != int(row["actor_seat"]) or deal_hash(game, actor) != row["initial_deal_sha256"]:
            raise RuntimeError("seed/seat initial-deal replay mismatch")
        if len(row["turns"]) < 2:
            raise RuntimeError("incomplete game trace")
        teacher_calls = 0
        for turn_no, event in enumerate(row["turns"]):
            player = game.turn
            if player != int(event["player"]) or len(game.bag) != int(event["bag_before"]):
                raise RuntimeError("turn/bag trace mismatch")
            legal = generate_plays(game.board, game.racks[player], lexicon)
            legal.extend(generate_exchanges(game.racks[player], len(game.bag)))
            legal.append(pass_move())
            matches = [m for m in legal if key(m) == event["move"]]
            if len(matches) != 1:
                raise RuntimeError(f"illegal or ambiguous move at game {game_index} turn {turn_no}")
            is_actor = player == actor
            eligible = PHASE_LO <= len(game.bag) <= PHASE_HI
            should_teacher = arm == "hybrid" and is_actor and eligible
            if (event["agent"] == "teacher") != should_teacher:
                raise RuntimeError("phase routing mismatch")
            if is_actor and not should_teacher and event["agent"] != "champion":
                raise RuntimeError("nonteacher challenger decision not made by champion")
            if not is_actor and event["agent"] != "macondo-zig-auto":
                raise RuntimeError("fixed opponent routing mismatch")
            elapsed = float(event["elapsed_ms"])
            if not 0 <= elapsed <= DEADLINE:
                raise RuntimeError("decision outside registered actor clock")
            teacher_calls += int(should_teacher)
            game.apply(matches[0])
            if [int(x) for x in event["scores_after"]] != game.scores:
                raise RuntimeError("score replay mismatch")
            if game.over and turn_no != len(row["turns"]) - 1:
                raise RuntimeError("trace continued after terminal game")
        game.assert_tile_invariant()
        if not game.over or row["terminal"] is not True or game.end_reason != row["end_reason"]:
            raise RuntimeError("terminal state mismatch")
        spread = int(_utility(game, actor))
        outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
        if spread != int(row["spread"]) or outcome != row["outcome"]:
            raise RuntimeError("terminal outcome replay mismatch")
        if teacher_calls != int(row["teacher_calls"]):
            raise RuntimeError("teacher activation count mismatch")
        actor_total = sum(float(t["elapsed_ms"]) for t in row["turns"] if int(t["player"]) == actor)
        opp_total = sum(float(t["elapsed_ms"]) for t in row["turns"] if int(t["player"]) != actor)
        if abs(actor_total - row["charged_ms"]["challenger"]) > 0.01 or abs(opp_total - row["charged_ms"]["opponent"]) > 0.01:
            raise RuntimeError("game-total clock accounting mismatch")
    by_arm_index = {(r["arm"], int(r["game_index"])): r for r in rows}
    for index in sorted({int(r["game_index"]) for r in rows}):
        c, h = by_arm_index[("control", index)], by_arm_index[("hybrid", index)]
        if c["seed"] != h["seed"] or c["initial_deal_sha256"] != h["initial_deal_sha256"]:
            raise RuntimeError("cross-arm initial deal mismatch")
    report = {"experiment": "M1292", "status": "PASS_INTEGRITY_OUTCOME_BLIND_AUDIT",
              "smoke": smoke, "games": len(rows), "result_sha256": sha(source),
              "macondo_exe_sha256": payload["macondo_exe_sha256"],
              "lexicon_sha256": payload["lexicon_sha256"],
              "all_games_terminal": True, "all_moves_legal": True,
              "phase_routing_exact": True, "initial_deals_matched": True,
              "clock_replay_pass": True,
              "teacher_calls": sum(int(r["teacher_calls"]) for r in rows),
              "outcome_fields_excluded": True}
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    audit("--smoke" in sys.argv)
