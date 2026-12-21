"""Mitsake custom-engine endpoint for the Macondo v1 autoplay protocol."""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import Move, pass_move
from scrabble_engine.rules import IllegalMove
from scrabble_engine.tiles import DISTRIBUTION, Tile

GCG_MOVE = re.compile(r"^>(p[12]):\s+(\S+)\s+(.+?)\s+\+(\d+)\s+(\d+)\s*$")
PLAYER_TAG = re.compile(r"^#player([12])\s+\S+\s+(.+?)\s*$")


def _rack(text: str) -> tuple[Tile, ...]:
    tiles = []
    for char in text.strip():
        if char == "?":
            tiles.append(Tile("?", True))
        elif char.isalpha():
            tiles.append(Tile(char.upper(), char.islower()))
        else:
            raise ValueError(f"invalid rack token: {char!r}")
    return tuple(tiles)


def _move_from_gcg(board: Board, text: str, score: int, lexicon: Lexicon) -> Move:
    token = text.strip()
    if token in {"-", "PASS", "(PASS)"}:
        move = pass_move()
    elif token.startswith("-"):
        exchanged = token[1:].replace("?", "?").upper()
        if not exchanged or not exchanged.isalpha() and "?" not in exchanged:
            raise ValueError(f"invalid GCG exchange: {token!r}")
        move = Move(kind="exchange", exchange=tuple(exchanged))
    else:
        move = parse_macondo_play_line(board, token, lexicon)
    if move.score != score:
        raise ValueError(f"GCG score mismatch: parsed={move.score}, recorded={score}, move={token!r}")
    return move


def _remove_from_rack(rack: tuple[Tile, ...], move: Move) -> tuple[Tile, ...]:
    remaining = list(rack)
    needed = ([Tile(p.letter, p.is_blank) for p in move.placements]
              if move.kind == "play" else
              [Tile("?", True) if letter == "?" else Tile(letter) for letter in move.exchange]
              if move.kind == "exchange" else [])
    for tile in needed:
        if move.kind == "play" and tile.is_blank:
            tile = Tile("?", True)
        for index, present in enumerate(remaining):
            if present.is_blank == tile.is_blank and present.letter == tile.letter:
                remaining.pop(index)
                break
        else:
            raise ValueError(f"recorded rack cannot make move {move.kind}: {move}")
    return tuple(remaining)


def reconstruct_view(gcg_path: Path, acting_rack: str, lexicon: Lexicon,
                     player_name: str = "CustomBot") -> PublicView:
    board = Board()
    scores = [0, 0]
    rack_sizes = [7, 7]
    bag_count = 86
    # Macondo game pairs reverse the opening seat in the second game. The
    # first GCG actor is therefore not always player 1.
    turn: int | None = None
    consecutive_zeros = 0
    names: dict[str, int] = {}
    own_player: int | None = None

    lines = gcg_path.read_text(encoding="utf-8-sig").splitlines()
    for raw in lines:
        tag = PLAYER_TAG.match(raw.strip())
        if tag:
            player_id = int(tag.group(1)) - 1
            names[f"p{player_id + 1}"] = player_id
            if player_name.casefold() in tag.group(2).casefold():
                own_player = player_id
            continue
        match = GCG_MOVE.match(raw.strip())
        if not match:
            continue
        player, rack_text, move_text, recorded_score, recorded_total = match.groups()
        actor = names.get(player, int(player[1]) - 1)
        if turn is None:
            turn = actor
        if actor != turn:
            raise ValueError(f"GCG actor order mismatch: expected={turn}, got={actor}")
        pre_rack = _rack(rack_text)
        rack_sizes[actor] = len(pre_rack)
        move = _move_from_gcg(board, move_text, int(recorded_score), lexicon)
        after_rack = _remove_from_rack(pre_rack, move)
        if move.kind == "play":
            for placement in move.placements:
                board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            draw = min(len(move.placements), bag_count)
            bag_count -= draw
            rack_sizes[actor] = min(7, len(after_rack) + draw)
        elif move.kind == "exchange":
            if bag_count < 7:
                raise ValueError("GCG exchange occurred with fewer than seven tiles in bag")
            rack_sizes[actor] = len(pre_rack)
        else:
            rack_sizes[actor] = len(pre_rack)
        scores[actor] += move.score
        if scores[actor] != int(recorded_total):
            raise ValueError(f"GCG cumulative score mismatch for {player}")
        consecutive_zeros = consecutive_zeros + 1 if move.score == 0 else 0
        turn = 1 - actor

    if own_player is None:
        raise ValueError(f"GCG does not identify custom player {player_name!r}")
    if turn is None:
        # With no recorded moves, player tags identify the opening seat.
        turn = own_player
    # Once the history has moves, its alternating actor sequence determines
    # the side to move. The rack supplied by Macondo belongs to that actor;
    # player names can be re-labelled when a paired game swaps seats.
    rack = _rack(acting_rack)
    if rack_sizes[turn] != len(rack):
        # The external protocol is authoritative for the acting rack; this also
        # handles a final draw on the opponent's turn without exposing it.
        rack_sizes[turn] = len(rack)
    board_count = board.tile_count()
    bag_count = 100 - board_count - rack_sizes[0] - rack_sizes[1]
    if not 0 <= bag_count <= 86:
        raise ValueError(f"invalid inferred bag size: {bag_count}")
    own_counts = Counter("?" if tile.is_blank else tile.letter for tile in rack)
    board_counts = Counter(
        "?" if tile.is_blank else tile.letter
        for row in board.grid for tile in row if tile is not None
    )
    unseen = Counter(DISTRIBUTION)
    unseen.subtract(board_counts)
    unseen.subtract(own_counts)
    if any(value < 0 for value in unseen.values()):
        raise ValueError("public board and rack exceed the English tile distribution")
    unseen += Counter()  # discard zero entries
    opponent_rack_size = rack_sizes[1 - turn]
    if len(rack) + opponent_rack_size + bag_count != 100 - board_count:
        raise ValueError("tile-count conservation failed in reconstructed public view")
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=opponent_rack_size,
        bag_count=bag_count,
        scores=(scores[0], scores[1]),
        player=turn,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=consecutive_zeros,
    )


def _response(move: Move, board: Board | None = None) -> dict:
    if move.kind == "pass":
        return {"action": "pass"}
    if move.kind == "exchange":
        return {"action": "exchange", "tiles": "".join(move.exchange)}
    if move.kind != "play" or not move.placements:
        raise ValueError(f"unsupported selected move: {move}")
    first_row, first_col = move.row, move.col
    if first_row < 0 or first_col < 0:
        first = min(move.placements, key=lambda placement: (placement.row, placement.col))
        first_row, first_col = first.row, first.col
    if move.direction == "H":
        position = f"{first_row + 1}{chr(ord('A') + first_col)}"
        ordered = sorted(move.placements, key=lambda placement: placement.col)
    elif move.direction == "V":
        position = f"{chr(ord('A') + first_col)}{first_row + 1}"
        ordered = sorted(move.placements, key=lambda placement: placement.row)
    else:
        raise ValueError(f"play has no direction: {move}")
    if board is None:
        tiles = "".join(placement.letter.lower() if placement.is_blank else placement.letter
                        for placement in ordered)
    else:
        placements = {(placement.row, placement.col): placement for placement in ordered}
        length = len(move.main_word)
        tokens = []
        for offset in range(length):
            row = first_row + (offset if move.direction == "V" else 0)
            col = first_col + (offset if move.direction == "H" else 0)
            if board.grid[row][col] is not None:
                tokens.append(".")
            else:
                placement = placements.get((row, col))
                if placement is None:
                    raise ValueError(f"move has a gap at {(row, col)}")
                tokens.append(placement.letter.lower() if placement.is_blank else placement.letter)
        tiles = "".join(tokens)
    return {"action": "place", "position": position, "tiles": tiles}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gcg", type=Path, required=True)
    parser.add_argument("--lexicon", default="NWL23")
    parser.add_argument("--rack", required=True)
    parser.add_argument("--player", default="CustomBot")
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    args = parser.parse_args()
    started = time.perf_counter()
    try:
        lex_path = default_lexicon_path()
        lexicon = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name=args.lexicon, path=str(lex_path))
        view = reconstruct_view(args.gcg, args.rack, lexicon, args.player)
        seed_material = args.gcg.read_bytes() + args.rack.encode("ascii")
        seed = int.from_bytes(__import__("hashlib").sha256(seed_material).digest()[:8], "little")
        agent = SearchAgent(seed=seed, candidates=args.candidates, trials=args.trials)
        move = agent.choose(view)
        response = _response(move, view.board)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if args.trace:
            args.trace.parent.mkdir(parents=True, exist_ok=True)
            record = {"player": view.player, "board_tiles": view.board.tile_count(),
                      "rack": args.rack, "action": response, "score": move.score,
                      "elapsed_ms": elapsed_ms, "bag_count": view.bag_count}
            with args.trace.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(record, separators=(",", ":")) + "\n")
        sys.stdout.write(json.dumps(response, separators=(",", ":")) + "\n")
        return 0
    except Exception as exc:
        if args.trace:
            try:
                public_history = []
                public_players = {}
                public_action_lines = []
                for line in args.gcg.read_text(encoding="utf-8-sig").splitlines():
                    tag = PLAYER_TAG.match(line.strip())
                    if tag:
                        public_players[f"p{tag.group(1)}"] = tag.group(2)
                    action_prefix = re.match(r"^>(p[12]):\s*(.*)$", line.strip())
                    if action_prefix:
                        parts = action_prefix.group(2).split(maxsplit=1)
                        public_action_lines.append({
                            "player": action_prefix.group(1),
                            "public_notation": parts[1] if len(parts) == 2 else "",
                        })
                    match = GCG_MOVE.match(line.strip())
                    if match:
                        player, _, notation_text, score, total = match.groups()
                        public_history.append({
                            "player": player, "notation": notation_text,
                            "score": int(score), "total": int(total),
                        })
                args.trace.parent.mkdir(parents=True, exist_ok=True)
                with args.trace.open("a", encoding="utf-8", newline="\n") as stream:
                    stream.write(json.dumps({
                        "error": f"{type(exc).__name__}: {exc}",
                        "custom_player": args.player,
                        "player_tags": public_players,
                        "public_action_lines": public_action_lines,
                        "public_history": public_history,
                    }, separators=(",", ":")) + "\n")
            except Exception:
                pass
        sys.stderr.write(f"Mitsake Macondo bridge error: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
