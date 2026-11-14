"""Build an opened-trace, rack-aware GCG history and matching public CGP."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scripts.m531_macondo_bot_inventory_audit import move_from_row

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = EXP / "M-530_panel.jsonl"
GCG_OUT = EXP / "M-537_retry1_history.gcg"
CGP_OUT = EXP / "M-537_retry1_target.cgp"
META_OUT = EXP / "M-537_retry1_fixture_metadata.json"
SEED = 20269678
GAME_INDEX = 0
TARGET_TURN = 9


def rack_text(rack) -> str:
    return "".join(sorted("?" if tile.is_blank else tile.letter for tile in rack))


def gcg_played_tiles(row: dict) -> tuple[str, str]:
    fields = row["move_notation"].split()
    if len(fields) != 3:
        raise RuntimeError(f"unrecognized play notation: {row['move_notation']}")
    position = fields[0]
    if position[0].isalpha():
        row0, col0 = int(position[1:]) - 1, ord(position[0].upper()) - ord("A")
        step_r, step_c = 1, 0
    else:
        row0, col0 = int(position[:-1]) - 1, ord(position[-1].upper()) - ord("A")
        step_r, step_c = 0, 1
    # GCG requires dots for every existing tile in the full main word. Mitsake
    # notation may omit an adjacent endpoint tile, so derive the span from the
    # replayed before/after boards instead of copying its word token.
    token = []
    for offset in range(15):
        rr, cc = row0 + step_r * offset, col0 + step_c * offset
        if rr >= 15 or cc >= 15:
            break
        before = row["board_before"][rr][cc]
        after = row["board_after"][rr][cc]
        if before != ".":
            token.append(".")
        elif after != ".":
            token.append(after)
        elif token:
            break
    if not token or not any(ch != "." for ch in token):
        raise RuntimeError(f"cannot derive GCG play span: {row['move_notation']}")
    return position, "".join(token)


def main() -> int:
    records = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line]
    rows = sorted((r for r in records if int(r["seed"]) == SEED and int(r["game_index"]) == GAME_INDEX),
                  key=lambda r: int(r["turn_index"]))
    target = next(r for r in rows if int(r["turn_index"]) == TARGET_TURN)
    game = Game.new(get_cached_lexicon(str(default_lexicon_path())), seed=SEED)
    current_player = int(target["player"])
    # Normalize GCG player order to the current actor, as game_to_cgp does.
    lines = ["#character-encoding UTF-8", f"#player1 macondo Macondo", f"#player2 mitsake Mitsake",
             "#lexicon NWL23"]
    for row in rows:
        turn = int(row["turn_index"])
        if turn >= TARGET_TURN:
            break
        if row["player"] != game.turn:
            raise RuntimeError(f"trace/player mismatch at turn {turn}")
        move = move_from_row(row)
        source_player = int(row["player"])
        rack = rack_text(game.racks[source_player])
        normalized_player = 0 if source_player == current_player else 1
        nick = "macondo" if normalized_player == 0 else "mitsake"
        if move.kind == "play":
            position, played = gcg_played_tiles(row)
            cumulative = int(row["scores_after"][source_player])
            lines.append(f">{nick}: {rack} {position} {played} +{int(row['move_score'])} {cumulative}")
        elif move.kind == "pass":
            cumulative = int(row["scores_after"][source_player])
            lines.append(f">{nick}: {rack} - +0 {cumulative}")
        elif move.kind == "exchange":
            cumulative = int(row["scores_after"][source_player])
            exchanged = "".join(move.exchange)
            lines.append(f">{nick}: {rack} -{exchanged} +0 {cumulative}")
        else:
            raise RuntimeError(f"unsupported trace action {move.kind}")
        game.apply(move)
        if (game.scores != row["scores_after"] or len(game.bag) != int(row["bag_count_after"])):
            raise RuntimeError(f"trace replay mismatch after turn {turn}")
    if game.turn != current_player or game.scores != target["scores_before"]:
        raise RuntimeError("replayed history does not end at target turn/scores")
    current_rack = rack_text(game.racks[current_player])
    # The current bot's rack is known. Leave its opponent's rack unknown.
    lines.append(f"#rack1 {current_rack}")
    gcg = "\n".join(lines) + "\n"
    cgp = game_to_cgp(game, on_turn=current_player, lexicon="NWL23", hide_opponent_rack=True)
    GCG_OUT.write_text(gcg, encoding="utf-8")
    CGP_OUT.write_text(cgp + "\n", encoding="utf-8")
    meta = {"seed": SEED, "game_index": GAME_INDEX, "target_turn": TARGET_TURN,
            "history_events": TARGET_TURN, "current_player_source_index": current_player,
            "normalized_current_player_index": 0, "current_rack": current_rack,
            "scores_normalized": [game.scores[current_player], game.scores[1-current_player]],
            "bag_count_source": len(game.bag), "cgpsha256": hashlib.sha256(cgp.encode()).hexdigest(),
            "gcg_sha256": hashlib.sha256(gcg.encode()).hexdigest(),
            "prior_move_kind": rows[TARGET_TURN-1]["move_kind"],
            "prior_move_tiles": sum(1 for a,b in zip(rows[TARGET_TURN-1]["board_before"], rows[TARGET_TURN-1]["board_after"])
                                     for x,y in zip(a,b) if x=="." and y!=".")}
    META_OUT.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
