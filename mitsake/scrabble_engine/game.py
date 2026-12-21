"""Full game state, WESPA end conditions, and save/load.

Hidden racks stay on the game. Agents receive PublicView, which exposes the
acting rack and the combined unseen multiset (bag plus opponent rack) but not
the split between them.
"""

from __future__ import annotations

import json
import random
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from .board import Board
from .lexicon import Lexicon
from .moves import Move, notation
from .rules import IllegalMove, score_placements
from .tiles import (
    EXCHANGE_MIN_BAG,
    RACK_SIZE,
    ZERO_TURNS_TO_END,
    Tile,
    make_bag,
    rack_token,
)

ENDGAME_DOUBLE = "wespa_double"
ENDGAME_TRANSFER = "transfer"


@dataclass(slots=True)
class PublicView:
    board: Board
    rack: tuple[Tile, ...]
    unseen: Counter
    opponent_rack_size: int
    bag_count: int
    scores: tuple[int, int]
    player: int
    lexicon: Lexicon
    endgame_mode: str
    consecutive_zeros: int


class Game:
    def __init__(self, lexicon: Lexicon, seed: int = 0, endgame_mode: str = ENDGAME_DOUBLE) -> None:
        self.lexicon = lexicon
        self.seed = seed
        self.endgame_mode = endgame_mode
        self.rng = random.Random(seed)
        self.board = Board()
        self.bag: list[Tile] = []
        self.racks: list[list[Tile]] = [[], []]
        self.scores = [0, 0]
        self.turn = 0
        self.consecutive_zeros = 0
        self.over = False
        self.end_reason: str | None = None
        self.adjustment: dict | None = None
        self.history: list[dict] = []

    @classmethod
    def new(cls, lexicon: Lexicon, seed: int = 0, endgame_mode: str = ENDGAME_DOUBLE) -> Game:
        game = cls(lexicon, seed=seed, endgame_mode=endgame_mode)
        game.bag = make_bag()
        game.rng.shuffle(game.bag)
        game.racks[0] = game._draw(RACK_SIZE)
        game.racks[1] = game._draw(RACK_SIZE)
        game.assert_tile_invariant()
        return game

    def tile_total(self) -> int:
        return self.board.tile_count() + len(self.racks[0]) + len(self.racks[1]) + len(self.bag)

    def blank_total(self) -> int:
        tiles = self.racks[0] + self.racks[1] + self.bag
        tiles.extend(cell for row in self.board.grid for cell in row if cell is not None)
        return sum(tile.is_blank for tile in tiles)

    def assert_tile_invariant(self) -> None:
        total = self.tile_total()
        blanks = self.blank_total()
        if total != 100 or blanks != 2:
            raise RuntimeError(f"tile invariant broken: tiles={total} blanks={blanks}")

    def public_view(self, player: int | None = None) -> PublicView:
        if player is None:
            player = self.turn
        opponent = 1 - player
        unseen: Counter = Counter()
        for tile in self.racks[opponent]:
            unseen["?" if tile.is_blank else tile.letter] += 1
        for tile in self.bag:
            unseen["?" if tile.is_blank else tile.letter] += 1
        return PublicView(
            board=self.board.copy(),
            rack=tuple(self.racks[player]),
            unseen=unseen,
            opponent_rack_size=len(self.racks[opponent]),
            bag_count=len(self.bag),
            scores=(self.scores[0], self.scores[1]),
            player=player,
            lexicon=self.lexicon,
            endgame_mode=self.endgame_mode,
            consecutive_zeros=self.consecutive_zeros,
        )

    def apply(self, move: Move) -> None:
        if self.over:
            raise IllegalMove("the game is over")
        if move.kind == "pass":
            self._finish_turn(0, "PASS")
        elif move.kind == "exchange":
            self._exchange(move.exchange)
        elif move.kind == "play":
            self._play(move)
        else:
            raise IllegalMove(f"unknown move kind {move.kind}")
        self.assert_tile_invariant()

    def status_text(self) -> str:
        lines = [self.board.render(), ""]
        lines.append(
            f"P0 {self.scores[0]}  rack {rack_token(self.racks[0])}   "
            f"P1 {self.scores[1]}  rack {rack_token(self.racks[1])}"
        )
        lines.append(
            f"turn P{self.turn}  bag {len(self.bag)}  "
            f"scoreless {self.consecutive_zeros}  "
            f"mode {self.endgame_mode}"
        )
        if self.over:
            lines.append(f"game over: {self.end_reason}")
        return "\n".join(lines)

    def _play(self, move: Move) -> None:
        scored = score_placements(
            self.board,
            move.placements,
            self.lexicon,
            direction=move.direction or None,
        )
        shown = Move(
            kind="play",
            placements=tuple(move.placements),
            score=scored.score,
            words=scored.words,
            main_word=scored.main_word,
            direction=scored.direction,
            row=scored.row,
            col=scored.col,
        )
        text = notation(self.board, shown)
        self._take_placements(move.placements)
        for placement in move.placements:
            self.board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        self.racks[self.turn].extend(self._draw(RACK_SIZE - len(self.racks[self.turn])))
        self._finish_turn(scored.score, text)

    def _exchange(self, letters: tuple[str, ...]) -> None:
        if len(self.bag) < EXCHANGE_MIN_BAG:
            raise IllegalMove(
                f"exchange requires at least {EXCHANGE_MIN_BAG} tiles in the bag, bag has {len(self.bag)}"
            )
        if not letters:
            raise IllegalMove("exchange needs at least one tile")
        removed = self._take_letters(letters)
        drawn = self._draw(len(removed))
        self.racks[self.turn].extend(drawn)
        self.bag.extend(removed)
        self.rng.shuffle(self.bag)
        self._finish_turn(0, "EXCH " + "".join(letters))

    def _finish_turn(self, score: int, text: str) -> None:
        player = self.turn
        self.scores[player] += score
        if score == 0:
            self.consecutive_zeros += 1
        else:
            self.consecutive_zeros = 0
        ended = None
        if not self.racks[player]:
            ended = self._settle_playout(player)
        elif self.consecutive_zeros >= ZERO_TURNS_TO_END:
            ended = self._settle_six_zeros()
        self.history.append(
            {
                "player": player,
                "notation": text,
                "score": score,
                "scores": [self.scores[0], self.scores[1]],
                "end": ended,
            }
        )
        if ended:
            self.over = True
            self.end_reason = ended
            return
        self.turn = 1 - player

    def _settle_playout(self, player: int) -> str:
        opponent = 1 - player
        rack_value = sum(tile.value for tile in self.racks[opponent])
        if self.endgame_mode == ENDGAME_DOUBLE:
            self.scores[player] += 2 * rack_value
            self.adjustment = {"mode": ENDGAME_DOUBLE, "player": player, "amount": 2 * rack_value}
        elif self.endgame_mode == ENDGAME_TRANSFER:
            self.scores[player] += rack_value
            self.scores[opponent] -= rack_value
            self.adjustment = {"mode": ENDGAME_TRANSFER, "player": player, "amount": rack_value}
        else:
            raise IllegalMove(f"unknown endgame mode {self.endgame_mode}")
        return "playout"

    def _settle_six_zeros(self) -> str:
        deducted = []
        for player in range(2):
            value = sum(tile.value for tile in self.racks[player])
            self.scores[player] -= value
            deducted.append(value)
        self.adjustment = {"mode": "six_zeros", "deducted": deducted}
        return "six_zeros"

    def _draw(self, count: int) -> list[Tile]:
        drawn: list[Tile] = []
        for _ in range(count):
            if not self.bag:
                break
            drawn.append(self.bag.pop())
        return drawn

    def _take_placements(self, placements) -> None:
        rack = self.racks[self.turn]
        used: set[int] = set()
        for placement in placements:
            found = None
            for index, tile in enumerate(rack):
                if index in used:
                    continue
                if placement.is_blank and tile.is_blank:
                    found = index
                    break
                if not placement.is_blank and not tile.is_blank and tile.letter == placement.letter:
                    found = index
                    break
            if found is None:
                need = placement.token()
                raise IllegalMove(f"rack does not have {need}")
            used.add(found)
        for index in sorted(used, reverse=True):
            rack.pop(index)

    def _take_letters(self, letters: tuple[str, ...]) -> list[Tile]:
        rack = self.racks[self.turn]
        removed: list[Tile] = []
        for letter in letters:
            found = None
            for index, tile in enumerate(rack):
                if letter == "?" and tile.is_blank:
                    found = index
                    break
                if letter != "?" and not tile.is_blank and tile.letter == letter:
                    found = index
                    break
            if found is None:
                raise IllegalMove(f"rack does not have {letter} to exchange")
            removed.append(rack.pop(found))
        return removed

    def to_dict(self) -> dict:
        data = {
            "version": 1,
            "seed": self.seed,
            "endgame_mode": self.endgame_mode,
            "lexicon_name": self.lexicon.name,
            "lexicon_path": self.lexicon.path,
            "turn": self.turn,
            "scores": list(self.scores),
            "consecutive_zeros": self.consecutive_zeros,
            "over": self.over,
            "end_reason": self.end_reason,
            "adjustment": self.adjustment,
            "racks": [[tile.token() for tile in rack] for rack in self.racks],
            "bag": [tile.token() for tile in self.bag],
            "board": [
                [None if cell is None else cell.token() for cell in row]
                for row in self.board.grid
            ],
            "history": self.history,
            "rng_state": _dump_rng(self.rng),
        }
        if len(self.lexicon.words) <= 5000:
            data["words"] = sorted(self.lexicon.words)
        return data

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict()), encoding="utf-8")

    @classmethod
    def from_dict(cls, data: dict, lexicon: Lexicon | None = None) -> Game:
        if lexicon is None:
            if "words" not in data:
                raise ValueError("a lexicon is required to load this game")
            lexicon = Lexicon(data["words"], name=data.get("lexicon_name", "memory"))
        game = cls(lexicon, seed=data["seed"], endgame_mode=data["endgame_mode"])
        game.turn = data["turn"]
        game.scores = list(data["scores"])
        game.consecutive_zeros = data["consecutive_zeros"]
        game.over = data["over"]
        game.end_reason = data["end_reason"]
        game.adjustment = data["adjustment"]
        game.racks = [[_tile_from_token(token) for token in rack] for rack in data["racks"]]
        game.bag = [_tile_from_token(token) for token in data["bag"]]
        game.board = Board()
        for row, line in enumerate(data["board"]):
            for col, token in enumerate(line):
                if token is not None:
                    game.board.grid[row][col] = _tile_from_token(token)
        game.board.sync_placed_count()
        game.history = data["history"]
        _load_rng(data["rng_state"], game.rng)
        game.assert_tile_invariant()
        return game

    @classmethod
    def load(cls, path: str | Path, lexicon: Lexicon | None = None) -> Game:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(data, lexicon)


def _tile_from_token(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    if token.islower():
        return Tile(token.upper(), True)
    return Tile(token, False)


def _dump_rng(rng: random.Random) -> list:
    version, state, gauss = rng.getstate()
    return [version, list(state), gauss]


def _load_rng(data: list, rng: random.Random) -> None:
    version, state, gauss = data
    rng.setstate((version, tuple(state), gauss))


# Safety cap, not a WESPA rule. A legal game ends on playout or six scoreless
# turns. Interleaving five scoreless turns with one-tile scores can pass 120
# turns, so a guard hit is an incomplete game and must not be scored as one.
TURN_GUARD = 120


def _telemetry_board(game: Game) -> list[str]:
    return [
        "".join(
            "." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
            for tile in row
        )
        for row in game.board.grid
    ]


def play_match(
    game: Game,
    agent_for_turn,
    *,
    max_turns: int = TURN_GUARD,
    turn_observer=None,
    rack_capture_player: int | None = None,
    public_view_capture_player: int | None = None,
) -> Game:
    """Play until a rules end. `agent_for_turn(player_index)` returns an agent.

    `max_turns` stops a non-terminating agent. It does not apply rack
    settlement. The resulting `end_reason` is `turn_limit`.
    """
    if max_turns < 1:
        raise ValueError("max_turns must be positive")
    guard = 0
    while not game.over and guard < max_turns:
        if turn_observer is None:
            agent = agent_for_turn(game.turn)
            game.apply(agent.choose(game.public_view()))
        else:
            player = game.turn
            scores_before = tuple(game.scores)
            board_before = _telemetry_board(game)
            bag_before = len(game.bag)
            racks_before = [len(rack) for rack in game.racks]
            acting_rack_before = (
                rack_token(game.racks[player]) if rack_capture_player == player else None
            )
            agent = agent_for_turn(player)
            public_view_before = (
                game.public_view(player)
                if public_view_capture_player == player
                else None
            )
            started = time.perf_counter()
            try:
                move = agent.choose(public_view_before or game.public_view())
            except Exception as exc:
                decision_elapsed_ms = (time.perf_counter() - started) * 1000.0
                error_event = {
                    "event_type": "decision_error",
                    "turn_index": guard,
                    "player": player,
                    "decision_elapsed_ms": round(decision_elapsed_ms, 3),
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                    "decision_provenance": getattr(agent, "last_turn_provenance", None),
                    "scores_before": list(scores_before),
                    "bag_count_before": bag_before,
                    "rack_sizes_before": racks_before,
                    "board_before": board_before,
                }
                if public_view_before is not None:
                    from .m692_public_data import serialize_view

                    error_event["public_view_before"] = serialize_view(public_view_before)
                turn_observer(error_event)
                raise
            decision_elapsed_ms = (time.perf_counter() - started) * 1000.0
            move_notation = notation(game.board, move)
            game.apply(move)
            event = {
                "turn_index": guard,
                "player": player,
                "move_kind": move.kind,
                "move_notation": move_notation,
                "move_words": list(move.words),
                "move_score": game.scores[player] - scores_before[player],
                "decision_elapsed_ms": round(decision_elapsed_ms, 3),
                "event_type": "completed_decision",
                "decision_provenance": getattr(agent, "last_turn_provenance", None),
                "scores_before": list(scores_before),
                "scores_after": list(game.scores),
                "bag_count_before": bag_before,
                "bag_count_after": len(game.bag),
                "rack_sizes_before": racks_before,
                "rack_sizes_after": [len(rack) for rack in game.racks],
                "board_before": board_before,
                "board_after": _telemetry_board(game),
                "game_over": game.over,
                "end_reason": game.end_reason,
            }
            if acting_rack_before is not None:
                event["acting_rack_before"] = acting_rack_before
            if public_view_before is not None:
                from .m692_public_data import serialize_view

                event["public_view_before"] = serialize_view(public_view_before)
                event["move_before"] = {
                    "kind": move.kind,
                    "placements": [
                        {
                            "row": int(p.row),
                            "col": int(p.col),
                            "letter": str(p.letter),
                            "is_blank": bool(p.is_blank),
                        }
                        for p in move.placements
                    ],
                    "exchange": list(move.exchange),
                    "score": int(move.score),
                    "words": list(move.words),
                }
            turn_observer(event)
        guard += 1
    if not game.over:
        game.over = True
        game.end_reason = "turn_limit"
    return game
