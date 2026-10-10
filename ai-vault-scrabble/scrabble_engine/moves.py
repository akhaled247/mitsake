"""Legal-move generation.

The generator walks a trie across each board line, starting only where a word
is allowed to begin, and only on lines that contain an anchor. An anchor is an
empty square orthogonally adjacent to a tile already on the board. On an empty
board the only anchor is the center. This is the Appel and Jacobson anchor
idea, implemented as a direct trie scan rather than a GADDAG. Cross-checks
reject letters that would create an illegal perpendicular word.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .board import BOARD_SIZE, ORTHOGONAL, Board, in_bounds
from .lexicon import Lexicon
from .rules import IllegalMove, Placement, score_placements
from .tiles import CENTER, EXCHANGE_MIN_BAG, LETTERS, Tile

_ALL_LETTERS = (1 << 26) - 1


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


def generate_plays(board: Board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> list[Move]:
    counts = _rack_counts(rack)
    anchors = _anchors(board)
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
                board, lexicon, counts, anchors, horizontal, fixed, anchor_indexes, found
            )
    moves = list(found.values())
    moves.sort(key=lambda move: (-move.score, move.main_word, move.row, move.col, move.direction))
    return moves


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


def _rack_counts(rack: tuple[Tile, ...] | list[Tile]) -> dict[str, int]:
    counts = {letter: 0 for letter in LETTERS}
    counts["?"] = 0
    for tile in rack:
        counts[_rack_letter(tile)] += 1
    return counts


def _anchors(board: Board) -> set[tuple[int, int]]:
    if board.is_empty():
        return {(CENTER, CENTER)}
    anchors: set[tuple[int, int]] = set()
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board.grid[row][col] is not None:
                continue
            for d_row, d_col in ORTHOGONAL:
                neighbor_row = row + d_row
                neighbor_col = col + d_col
                if in_bounds(neighbor_row, neighbor_col) and board.grid[neighbor_row][neighbor_col] is not None:
                    anchors.add((row, col))
                    break
    return anchors


def _coord(fixed: int, index: int, horizontal: bool) -> tuple[int, int]:
    if horizontal:
        return fixed, index
    return index, fixed


def _bit(mask: int, letter: str) -> bool:
    return (mask & (1 << (ord(letter) - 65))) != 0


def _cross_mask(board: Board, lexicon: Lexicon, row: int, col: int, horizontal: bool) -> int:
    if horizontal:
        d_row, d_col = 1, 0
    else:
        d_row, d_col = 0, 1
    before: list[str] = []
    cursor_row = row - d_row
    cursor_col = col - d_col
    while in_bounds(cursor_row, cursor_col) and board.grid[cursor_row][cursor_col] is not None:
        before.append(board.grid[cursor_row][cursor_col].letter)
        cursor_row -= d_row
        cursor_col -= d_col
    before.reverse()
    after: list[str] = []
    cursor_row = row + d_row
    cursor_col = col + d_col
    while in_bounds(cursor_row, cursor_col) and board.grid[cursor_row][cursor_col] is not None:
        after.append(board.grid[cursor_row][cursor_col].letter)
        cursor_row += d_row
        cursor_col += d_col
    if not before and not after:
        return _ALL_LETTERS
    prefix = "".join(before)
    suffix = "".join(after)
    mask = 0
    for index, letter in enumerate(LETTERS):
        if prefix + letter + suffix in lexicon.words:
            mask |= 1 << index
    return mask


def _scan_line(
    board: Board,
    lexicon: Lexicon,
    counts: dict[str, int],
    anchors: set[tuple[int, int]],
    horizontal: bool,
    fixed: int,
    anchor_indexes: list[int],
    found: dict[tuple, Move],
) -> None:
    masks: dict[int, int] = {}
    board_empty = board.is_empty()

    def mask_at(index: int) -> int:
        cached = masks.get(index)
        if cached is None:
            row, col = _coord(fixed, index, horizontal)
            cached = _cross_mask(board, lexicon, row, col, horizontal)
            masks[index] = cached
        return cached

    def covers(placed: list[tuple[int, int, str, bool]]) -> bool:
        if board_empty:
            return any(row == CENTER and col == CENTER for row, col, _letter, _blank in placed)
        return any((row, col) in anchors for row, col, _letter, _blank in placed)

    def record(placed: list[tuple[int, int, str, bool]]) -> None:
        if not placed or not covers(placed):
            return
        key = tuple(sorted(placed))
        if key in found:
            return
        placements = tuple(Placement(row, col, letter, is_blank) for row, col, letter, is_blank in placed)
        try:
            scored = score_placements(
                board,
                placements,
                lexicon,
                direction="H" if horizontal else "V",
            )
        except IllegalMove as error:
            raise RuntimeError(f"generator emitted an illegal play: {error.reason}") from error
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
        for letter, child in node.children.items():
            if counts[letter] <= 0 or not _bit(mask, letter):
                continue
            counts[letter] -= 1
            placed.append((row, col, letter, False))
            walk(child, index + 1, placed)
            placed.pop()
            counts[letter] += 1
        if counts["?"] > 0:
            for letter, child in node.children.items():
                if not _bit(mask, letter):
                    continue
                counts["?"] -= 1
                placed.append((row, col, letter, True))
                walk(child, index + 1, placed)
                placed.pop()
                counts["?"] += 1

    last_anchor = anchor_indexes[-1]
    for start in range(last_anchor + 1):
        if start > 0 and _cell(board, fixed, start - 1, horizontal) is not None:
            continue
        if all(anchor < start for anchor in anchor_indexes):
            continue
        walk(lexicon.root, start, [])


def _cell(board: Board, fixed: int, index: int, horizontal: bool) -> Tile | None:
    row, col = _coord(fixed, index, horizontal)
    return board.grid[row][col]
