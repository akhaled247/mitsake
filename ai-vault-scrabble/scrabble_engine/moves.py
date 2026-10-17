"""Legal-move generation.

The generator walks a trie across each board line, starting only where a word
is allowed to begin, and only on lines that contain an anchor. An anchor is an
empty square orthogonally adjacent to a tile already on the board. On an empty
board the only anchor is the center. This is the Appel and Jacobson anchor
idea, implemented as a direct trie scan rather than a GADDAG. Cross-checks
reject letters that would create an illegal perpendicular word.
"""

from __future__ import annotations

import os
from collections import Counter
from dataclasses import dataclass

from .board import BOARD_SIZE, Board, in_bounds
from .lexicon import Lexicon
from .move_gen_context import BoardGenContext, get_board_gen_context
from .rules import IllegalMove, Placement, placement_score_total, score_placements
from .tiles import CENTER, EXCHANGE_MIN_BAG, LETTERS, Tile

_BLANK_RACK_IDX = 26
_LETTER_RACK_IDX = {letter: index for index, letter in enumerate(LETTERS)}


@dataclass(frozen=True, slots=True)
class Move:
    kind: str
    placements: tuple[Placement, ...] = ()
    score: int = 0
    words: tuple[str, ...] = ()
    main_word: str = ""
    direction: str = ""
    row: int = -1
    col: int = -1
    exchange: tuple[str, ...] = ()

    def placement_key(self) -> tuple:
        return tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in self.placements))


def tie_key(move: Move) -> tuple:
    return (
        move.main_word,
        move.row,
        move.col,
        move.direction,
        tuple((item.row, item.col, item.letter, item.is_blank) for item in move.placements),
        move.exchange,
    )


@dataclass(frozen=True, slots=True)
class PlaySearchSummary:
    """Aggregate over legal plays without materializing the move list."""

    max_score: int
    count: int


@dataclass(frozen=True, slots=True)
class BestPlayResult:
    """Best legal play by ``(score, tie_key)`` and total play count."""

    best: Move | None
    count: int


def generate_plays(board: Board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> list[Move]:
    counts = _rack_counts(rack)
    ctx = get_board_gen_context(board, lexicon)
    anchors = ctx.anchors
    if not anchors:
        return []
    found: dict[tuple, Move] = {}
    for horizontal in (True, False):
        for fixed in range(BOARD_SIZE):
            anchor_indexes = [
                index
                for index in range(BOARD_SIZE)
                if _coord(fixed, index, horizontal) in anchors
            ]
            if not anchor_indexes:
                continue
            _scan_line(
                board,
                lexicon,
                counts,
                anchors,
                horizontal,
                fixed,
                anchor_indexes,
                found,
                ctx,
                max_only=False,
            )
    moves = list(found.values())
    moves.sort(key=lambda move: (-move.score, move.main_word, move.row, move.col, move.direction))
    return moves


def _native_movegen_enabled() -> bool:
    return os.environ.get("SCRABBLE_NATIVE") == "1" or (
        os.environ.get("SCRABBLE_ENGINE", "python").strip().lower() == "rust"
    )


def generate_plays_max_score(
    board: Board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon
) -> PlaySearchSummary:
    """Maximum immediate score and count of legal plays (for search reply evaluation)."""
    if _native_movegen_enabled():
        from .native_bridge import native_max_play_score

        return native_max_play_score(board, rack, lexicon)
    counts = _rack_counts(rack)
    ctx = get_board_gen_context(board, lexicon)
    anchors = ctx.anchors
    if not anchors:
        return PlaySearchSummary(max_score=0, count=0)
    seen: set[tuple] = set()
    max_score = 0
    count = 0
    for horizontal in (True, False):
        for fixed in range(BOARD_SIZE):
            anchor_indexes = [
                index
                for index in range(BOARD_SIZE)
                if _coord(fixed, index, horizontal) in anchors
            ]
            if not anchor_indexes:
                continue
            max_score, count = _scan_line(
                board,
                lexicon,
                counts,
                anchors,
                horizontal,
                fixed,
                anchor_indexes,
                seen,
                ctx,
                max_only=True,
                max_score=max_score,
                play_count=count,
            )
    return PlaySearchSummary(max_score=max_score, count=count)


def generate_plays_best(
    board: Board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon
) -> BestPlayResult:
    """Return the maximizing play for depth-2 simulation without listing all plays."""
    if _native_movegen_enabled():
        from .native_bridge import native_best_play

        return native_best_play(board, rack, lexicon)
    counts = _rack_counts(rack)
    ctx = get_board_gen_context(board, lexicon)
    anchors = ctx.anchors
    if not anchors:
        return BestPlayResult(best=None, count=0)
    seen: set[tuple] = set()
    holder = _BestScanHolder()
    for horizontal in (True, False):
        for fixed in range(BOARD_SIZE):
            anchor_indexes = [
                index
                for index in range(BOARD_SIZE)
                if _coord(fixed, index, horizontal) in anchors
            ]
            if not anchor_indexes:
                continue
            _scan_line(
                board,
                lexicon,
                counts,
                anchors,
                horizontal,
                fixed,
                anchor_indexes,
                seen,
                ctx,
                max_only=True,
                best_holder=holder,
            )
    return BestPlayResult(best=holder.best, count=holder.count)


class _BestScanHolder:
    __slots__ = ("best", "count")

    def __init__(self) -> None:
        self.best: Move | None = None
        self.count = 0


def generate_exchanges(rack: tuple[Tile, ...] | list[Tile], bag_count: int) -> list[Move]:
    if bag_count < EXCHANGE_MIN_BAG or not rack:
        return []
    letters = [_rack_letter(tile) for tile in rack]
    unique: set[tuple[str, ...]] = set()
    keys = sorted(Counter(letters))
    counts = Counter(letters)

    def walk(index: int, chosen: list[str]) -> None:
        if index == len(keys):
            if chosen:
                unique.add(tuple(sorted(chosen)))
            return
        key = keys[index]
        for count in range(counts[key] + 1):
            walk(index + 1, chosen + [key] * count)

    walk(0, [])
    return [Move(kind="exchange", exchange=choice) for choice in sorted(unique)]


def pass_move() -> Move:
    return Move(kind="pass")


def all_actions(board: Board, rack: list[Tile] | tuple[Tile, ...], lexicon: Lexicon, bag_count: int) -> list[Move]:
    actions = generate_plays(board, rack, lexicon)
    actions.extend(generate_exchanges(rack, bag_count))
    actions.append(pass_move())
    return actions


def parse_at(token: str) -> tuple[str, int, int]:
    raw = token.strip().upper()
    if not raw:
        raise IllegalMove("missing coordinate")
    if raw[0].isalpha():
        direction = "V"
        col = ord(raw[0]) - ord("A")
        if len(raw) < 2 or not raw[1:].isdigit():
            raise IllegalMove(f"bad coordinate {token}")
        row = int(raw[1:]) - 1
    else:
        direction = "H"
        if not raw[-1].isalpha() or not raw[:-1].isdigit():
            raise IllegalMove(f"bad coordinate {token}")
        col = ord(raw[-1]) - ord("A")
        row = int(raw[:-1]) - 1
    if not in_bounds(row, col):
        raise IllegalMove(f"coordinate {token} is off the board")
    return direction, row, col


def placements_from_word(board: Board, at: str, word: str) -> tuple[str, list[Placement]]:
    direction, row, col = parse_at(at)
    placements: list[Placement] = []
    for character in word:
        if not character.isalpha():
            raise IllegalMove(f"bad character {character!r} in word")
        if not in_bounds(row, col):
            raise IllegalMove("word runs off the board")
        letter = character.upper()
        is_blank = character.islower()
        existing = board.grid[row][col]
        if existing is not None:
            if existing.letter != letter:
                raise IllegalMove(
                    f"board has {existing.token()} where {at} {word} needs {character}"
                )
        else:
            placements.append(Placement(row, col, letter, is_blank))
        if direction == "H":
            col += 1
        else:
            row += 1
    if not placements:
        raise IllegalMove("that word does not place a new tile")
    return direction, placements


def notation(board: Board, move: Move) -> str:
    if move.kind == "pass":
        return "PASS"
    if move.kind == "exchange":
        return "EXCH " + "".join(move.exchange)
    placed = {(item.row, item.col): item for item in move.placements}
    characters: list[str] = []
    row, col = move.row, move.col
    for _ in move.main_word:
        placement = placed.get((row, col))
        if placement is not None:
            characters.append(placement.token())
        else:
            tile = board.grid[row][col]
            characters.append(tile.token() if tile is not None else "?")
        if move.direction == "H":
            col += 1
        else:
            row += 1
    column = chr(ord("A") + move.col)
    row_number = str(move.row + 1)
    square = f"{row_number}{column}" if move.direction == "H" else f"{column}{row_number}"
    return f"{square} {''.join(characters)} {move.score}"


def _rack_letter(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def _rack_counts(rack: tuple[Tile, ...] | list[Tile]) -> list[int]:
    counts = [0] * 27
    for tile in rack:
        if tile.is_blank:
            counts[_BLANK_RACK_IDX] += 1
        else:
            counts[_LETTER_RACK_IDX[tile.letter]] += 1
    return counts


def _coord(fixed: int, index: int, horizontal: bool) -> tuple[int, int]:
    if horizontal:
        return fixed, index
    return index, fixed


def _scan_line(
    board: Board,
    lexicon: Lexicon,
    counts: list[int],
    anchors: set[tuple[int, int]],
    horizontal: bool,
    fixed: int,
    anchor_indexes: list[int],
    found: dict[tuple, Move] | set[tuple],
    ctx: BoardGenContext,
    *,
    max_only: bool,
    max_score: int = 0,
    play_count: int = 0,
    best_holder: _BestScanHolder | None = None,
) -> tuple[int, int] | None:
    board_empty = board.is_empty()
    running_max = max_score
    running_count = play_count

    def mask_at(index: int) -> int:
        row, col = _coord(fixed, index, horizontal)
        return ctx.cross_mask(board, lexicon, row, col, horizontal)

    def covers(placed: list[tuple[int, int, str, bool]]) -> bool:
        if board_empty:
            return any(row == CENTER and col == CENTER for row, col, _letter, _blank in placed)
        return any((row, col) in anchors for row, col, _letter, _blank in placed)

    def record(placed: list[tuple[int, int, str, bool]]) -> None:
        nonlocal running_max, running_count
        if not placed or not covers(placed):
            return
        key = tuple(sorted(placed))
        if key in found:
            return
        placements = tuple(Placement(row, col, letter, is_blank) for row, col, letter, is_blank in placed)
        axis = "H" if horizontal else "V"
        try:
            if max_only and best_holder is None:
                total = placement_score_total(
                    board,
                    placements,
                    lexicon,
                    direction=axis,
                    enforce_connection=False,
                )
            else:
                scored = score_placements(
                    board,
                    placements,
                    lexicon,
                    direction=axis,
                    enforce_connection=False,
                )
        except IllegalMove as error:
            raise RuntimeError(f"generator emitted an illegal play: {error.reason}") from error
        if max_only:
            found.add(key)
            running_count += 1
            if best_holder is not None:
                move = Move(
                    kind="play",
                    placements=placements,
                    score=scored.score,
                    words=scored.words,
                    main_word=scored.main_word,
                    direction=scored.direction,
                    row=scored.row,
                    col=scored.col,
                )
                if best_holder.best is None or (move.score, tie_key(move)) > (
                    best_holder.best.score,
                    tie_key(best_holder.best),
                ):
                    best_holder.best = move
                best_holder.count += 1
            elif total > running_max:
                running_max = total
            return
        found[key] = Move(
            kind="play",
            placements=placements,
            score=scored.score,
            words=scored.words,
            main_word=scored.main_word,
            direction=scored.direction,
            row=scored.row,
            col=scored.col,
        )

    def walk(node, index: int, placed: list[tuple[int, int, str, bool]]) -> None:
        if index > 0 or placed:
            # A completed word may end only when the next square is empty or off-board.
            if node.terminal and (index == BOARD_SIZE or _cell(board, fixed, index, horizontal) is None):
                record(placed)
        if index >= BOARD_SIZE:
            return
        cell = _cell(board, fixed, index, horizontal)
        if cell is not None:
            child = node.children.get(cell.letter)
            if child is not None:
                walk(child, index + 1, placed)
            return
        mask = mask_at(index)
        row, col = _coord(fixed, index, horizontal)
        edges = node.edges
        for letter, child in edges:
            letter_idx = ord(letter) - 65
            if (mask & (1 << letter_idx)) == 0:
                continue
            on_rack = counts[letter_idx]
            if on_rack > 0:
                counts[letter_idx] = on_rack - 1
                placed.append((row, col, letter, False))
                walk(child, index + 1, placed)
                placed.pop()
                counts[letter_idx] = on_rack
        blanks = counts[_BLANK_RACK_IDX]
        if blanks > 0:
            for letter, child in edges:
                letter_idx = ord(letter) - 65
                if (mask & (1 << letter_idx)) == 0:
                    continue
                counts[_BLANK_RACK_IDX] = blanks - 1
                placed.append((row, col, letter, True))
                walk(child, index + 1, placed)
                placed.pop()
            counts[_BLANK_RACK_IDX] = blanks

    last_anchor = anchor_indexes[-1]
    for start in range(last_anchor + 1):
        if start > 0 and _cell(board, fixed, start - 1, horizontal) is not None:
            continue
        if all(anchor < start for anchor in anchor_indexes):
            continue
        walk(lexicon.root, start, [])
    if max_only:
        return running_max, running_count
    return None


def _cell(board: Board, fixed: int, index: int, horizontal: bool) -> Tile | None:
    row, col = _coord(fixed, index, horizontal)
    return board.grid[row][col]
