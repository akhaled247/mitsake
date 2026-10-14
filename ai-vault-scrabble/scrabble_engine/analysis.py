"""One-position analysis: your rack only, or both racks known.

The suggestion is a legal play on the board you supply. It does not continue a
saved game and it does not look at a hidden rack unless you type that rack in.
"""

from __future__ import annotations

from collections import Counter

from .agents import SearchAgent, _fallback_exchange
from .board import BOARD_SIZE, Board
from .evaluate import equity, leave_value, remaining_letters, tie_key
from .game import PublicView
from .lexicon import Lexicon
from .moves import Move, generate_plays, notation
from .rules import IllegalMove
from .tiles import DISTRIBUTION, LETTERS, LETTER_VALUES, RACK_SIZE, Tile

EVAL_SPAN = 80.0
NEUTRAL_REPLY_WIDTH = 8


def parse_rack(text: str, *, label: str = "rack") -> list[Tile]:
    tiles: list[Tile] = []
    for ch in str(text or ""):
        if ch.isspace() or ch in ",.;":
            continue
        if ch == "?":
            tiles.append(Tile("?", True))
            continue
        letter = ch.upper()
        if letter not in LETTER_VALUES:
            raise ValueError(f"{label}: {ch!r} is not a tile")
        tiles.append(Tile(letter, False))
    if len(tiles) > RACK_SIZE:
        raise ValueError(f"{label} has {len(tiles)} tiles; maximum is {RACK_SIZE}")
    return tiles


def board_from_cells(cells: object) -> Board:
    board = Board()
    if cells is None:
        return board
    if not isinstance(cells, list):
        raise ValueError("board must be a list of squares")
    seen: set[tuple[int, int]] = set()
    for item in cells:
        if not isinstance(item, dict):
            raise ValueError("each board square must be an object")
        try:
            row = int(item["row"])
            col = int(item["col"])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"bad board square: {error}") from error
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            raise ValueError(f"square out of range: {row},{col}")
        if (row, col) in seen:
            raise ValueError(f"duplicate square: {row},{col}")
        seen.add((row, col))
        letter = str(item.get("letter", "")).strip()
        is_blank = bool(item.get("is_blank", False))
        if not letter:
            raise ValueError(f"square {row},{col} needs a letter")
        if len(letter) != 1:
            raise ValueError(f"square {row},{col} letter must be one character")
        if is_blank:
            face = letter.upper()
            if face not in LETTER_VALUES:
                raise ValueError(f"bad blank letter at {row},{col}")
            tile = Tile(face, True)
        else:
            face = letter.upper()
            if face not in LETTER_VALUES:
                raise ValueError(f"bad letter at {row},{col}")
            tile = Tile(face, False)
        board.place(row, col, tile)
    return board


def _consume(used: Counter, tile: Tile) -> None:
    used["?" if tile.is_blank else tile.letter] += 1


def _check_distribution(used: Counter) -> None:
    for letter, count in used.items():
        limit = DISTRIBUTION.get(letter, 0)
        if count > limit:
            name = "blanks" if letter == "?" else letter
            raise ValueError(f"too many {name}: {count} on the position, set has {limit}")


def _remaining_pool(used: Counter) -> Counter:
    pool: Counter = Counter()
    for letter, count in DISTRIBUTION.items():
        left = count - used.get(letter, 0)
        if left > 0:
            pool[letter] = left
    return pool


def _pool_to_tiles(pool: Counter) -> list[Tile]:
    tiles: list[Tile] = []
    for letter, count in pool.items():
        blank = letter == "?"
        for _ in range(count):
            tiles.append(Tile("?" if blank else letter, blank))
    return tiles


def _move_record(board: Board, rack: list[Tile], move: Move) -> dict:
    eq = equity(board, rack, move) if move.kind == "play" else 0.0
    leave = ""
    if move.kind == "play":
        leave = "".join(remaining_letters(rack, move.placements))
    return {
        "kind": move.kind,
        "notation": notation(board, move),
        "score": move.score,
        "equity": round(eq, 2),
        "leave": leave,
        "leave_value": round(leave_value(list(leave)), 2) if leave else 0.0,
        "main_word": move.main_word,
        "words": list(move.words),
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
        "exchange": list(move.exchange),
        "placements": [
            {
                "row": item.row,
                "col": item.col,
                "letter": item.letter,
                "is_blank": item.is_blank,
            }
            for item in move.placements
        ],
    }


def _rank_plays(board: Board, rack: list[Tile], lexicon: Lexicon) -> list[Move]:
    plays = generate_plays(board, rack, lexicon)
    return sorted(
        plays,
        key=lambda move: (equity(board, rack, move), move.score, tie_key(move)),
        reverse=True,
    )


def _best_reply(board: Board, rack: list[Tile], lexicon: Lexicon) -> tuple[Move | None, float]:
    ranked = _rank_plays(board, rack, lexicon)
    if not ranked:
        return None, 0.0
    move = ranked[0]
    return move, equity(board, rack, move)


def _board_after(board: Board, move: Move) -> Board:
    after = board.copy()
    if move.kind != "play":
        return after
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return after


def _eval_bar(points: float, *, top: str, bottom: str, detail: str) -> dict:
    clamped = max(-EVAL_SPAN, min(EVAL_SPAN, points))
    share = 0.5 + clamped / (2.0 * EVAL_SPAN)
    sign = "+" if points > 0 else ""
    return {
        "points": round(points, 1),
        "you_share": round(share, 4),
        "span": EVAL_SPAN,
        "top": top,
        "bottom": bottom,
        "label": f"{top} {sign}{points:.1f}",
        "detail": detail,
    }


def _fallback_record(board: Board, rack: list[Tile], bag_count: int, lexicon: Lexicon) -> dict:
    view = PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter(),
        opponent_rack_size=0,
        bag_count=bag_count,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    move = _fallback_exchange(view)
    return _move_record(board, rack, move)


def analyze_position(
    lexicon: Lexicon,
    *,
    mode: str,
    board_cells: object,
    rack_text: str,
    opponent_rack_text: str = "",
    turn: int = 0,
    your_score: int = 0,
    opponent_score: int = 0,
    opponent_rack_size: int | None = None,
    agent: str = "heuristic",
    top: int = 8,
    search_candidates: int = 6,
    search_trials: int = 4,
    search_seed: int = 0,
) -> dict:
    if mode not in ("mine", "neutral"):
        raise ValueError("mode must be mine or neutral")
    if agent not in ("heuristic", "greedy", "search"):
        raise ValueError("agent must be heuristic, greedy, or search")
    if turn not in (0, 1):
        raise ValueError("turn must be 0 or 1")
    top = max(1, min(int(top), 20))

    board = board_from_cells(board_cells)
    rack_a = parse_rack(rack_text, label="your rack" if mode == "mine" else "rack A")
    rack_b = parse_rack(opponent_rack_text, label="rack B") if mode == "neutral" else []

    used: Counter = Counter()
    for row in board.grid:
        for tile in row:
            if tile is not None:
                _consume(used, tile)
    for tile in rack_a:
        _consume(used, tile)
    for tile in rack_b:
        _consume(used, tile)
    _check_distribution(used)
    pool = _remaining_pool(used)
    remaining = sum(pool.values())

    if mode == "mine":
        size = RACK_SIZE if opponent_rack_size is None else int(opponent_rack_size)
        if size < 0 or size > RACK_SIZE:
            raise ValueError("opponent rack size must be from 0 to 7")
        if size > remaining:
            raise ValueError(
                f"opponent rack size {size} is larger than the {remaining} tiles still off the board"
            )
        bag_count = remaining - size
        actor = rack_a
        waiter: list[Tile] = []
        stm_score = int(your_score)
        other_score = int(opponent_score)
        top_name = "You"
        bottom_name = "Opponent"
    else:
        if turn == 0:
            actor, waiter = rack_a, rack_b
            stm_score, other_score = int(your_score), int(opponent_score)
            top_name, bottom_name = "Rack A", "Rack B"
        else:
            actor, waiter = rack_b, rack_a
            stm_score, other_score = int(opponent_score), int(your_score)
            top_name, bottom_name = "Rack B", "Rack A"
        bag_count = remaining
        size = len(waiter)

    ranked = _rank_plays(board, actor, lexicon)
    if agent == "greedy" and ranked:
        ranked = sorted(ranked, key=lambda move: (move.score, equity(board, actor, move)), reverse=True)

    choice: Move | None
    reply_move: Move | None = None
    reply_equity = 0.0
    engine_name = agent

    if not ranked:
        choice = None
        suggestion = _fallback_record(board, actor, bag_count, lexicon)
        our_equity = 0.0
    elif mode == "neutral":
        engine_name = "known-reply" if agent != "greedy" else "known-reply-score"
        width = min(NEUTRAL_REPLY_WIDTH, len(ranked))
        best_move = ranked[0]
        best_value = -10**18
        best_reply_move: Move | None = None
        best_reply_eq = 0.0
        for move in ranked[:width]:
            after = _board_after(board, move)
            reply, reply_eq = _best_reply(after, waiter, lexicon)
            if agent == "greedy":
                value = move.score - (reply.score if reply is not None else 0)
            else:
                value = equity(board, actor, move) - reply_eq
            if value > best_value:
                best_value = value
                best_move = move
                best_reply_move = reply
                best_reply_eq = reply_eq
        choice = best_move
        reply_move = best_reply_move
        reply_equity = best_reply_eq
        our_equity = equity(board, actor, choice)
        suggestion = _move_record(board, actor, choice)
    elif agent == "search":
        unseen = Counter({letter: count for letter, count in pool.items()})
        view = PublicView(
            board=board.copy(),
            rack=tuple(actor),
            unseen=unseen,
            opponent_rack_size=size,
            bag_count=bag_count,
            scores=(stm_score, other_score),
            player=0,
            lexicon=lexicon,
            endgame_mode="wespa_double",
            consecutive_zeros=0,
        )
        agent_obj = SearchAgent(
            seed=int(search_seed),
            candidates=int(search_candidates),
            trials=int(search_trials),
            exact_endgame=False,
        )
        choice = agent_obj.choose(view)
        if choice.kind != "play":
            suggestion = _move_record(board, actor, choice)
            our_equity = 0.0
        else:
            try:
                our_equity = equity(board, actor, choice)
            except IllegalMove:
                our_equity = float(choice.score)
            suggestion = _move_record(board, actor, choice)
        engine_name = "search"
    else:
        choice = ranked[0]
        our_equity = equity(board, actor, choice)
        suggestion = _move_record(board, actor, choice)

    listed = [_move_record(board, actor, move) for move in ranked[:top]]
    if suggestion["kind"] == "play" and listed:
        key = (suggestion["row"], suggestion["col"], suggestion["direction"], suggestion["main_word"])
        if not any(
            (item["row"], item["col"], item["direction"], item["main_word"]) == key for item in listed
        ):
            listed.insert(0, suggestion)
            listed = listed[:top]

    spread = stm_score - other_score
    if mode == "neutral":
        points = spread + our_equity - reply_equity
        detail = (
            f"To-move lead {spread:+.0f}, this equity {our_equity:.1f}, "
            f"known reply equity {reply_equity:.1f}."
        )
    else:
        points = spread + our_equity
        detail = (
            f"Your lead {spread:+.0f} plus this move's equity {our_equity:.1f}. "
            "The other rack is hidden, so the bar does not subtract a reply."
        )

    reply_record = None
    if reply_move is not None and choice is not None:
        reply_record = _move_record(_board_after(board, choice), waiter, reply_move)

    return {
        "mode": mode,
        "engine": engine_name,
        "turn": 0 if mode == "mine" else turn,
        "bag_count": bag_count,
        "opponent_rack_size": size,
        "tiles_on_board": board.tile_count(),
        "suggestion": suggestion,
        "reply": reply_record,
        "moves": listed,
        "eval": _eval_bar(points, top=top_name, bottom=bottom_name, detail=detail),
    }
