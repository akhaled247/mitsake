"""15×15 board and the standard premium layout."""

from __future__ import annotations

from .tiles import BOARD_SIZE, CENTER, Tile

# Row-major premium map. Characters: T triple word, D double word,
# 3 triple letter, 2 double letter, . ordinary. Center is a double word.
_ROWS = (
    "T..2...T...2..T",
    ".D...3...3...D.",
    "..D...2.2...D..",
    "2..D...2...D..2",
    "....D.....D....",
    ".3...3...3...3.",
    "..2...2.2...2..",
    "T..2...D...2..T",
    "..2...2.2...2..",
    ".3...3...3...3.",
    "....D.....D....",
    "2..D...2...D..2",
    "..D...2.2...D..",
    ".D...3...3...D.",
    "T..2...T...2..T",
)

_CHAR_TO_PREMIUM = {"T": "TW", "D": "DW", "3": "TL", "2": "DL", ".": ""}


def _build_premiums() -> tuple[tuple[str, ...], ...]:
    rows: list[tuple[str, ...]] = []
    for raw in _ROWS:
        if len(raw) != BOARD_SIZE:
            raise RuntimeError("premium row is not 15 squares")
        rows.append(tuple(_CHAR_TO_PREMIUM[ch] for ch in raw))
    return tuple(rows)


PREMIUMS: tuple[tuple[str, ...], ...] = _build_premiums()

_EMPTY_MARK = {"": ".", "DL": "2", "TL": "3", "DW": "+", "TW": "#"}
ORTHOGONAL = ((0, 1), (0, -1), (1, 0), (-1, 0))


def in_bounds(row: int, col: int) -> bool:
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


class Board:
    def __init__(self) -> None:
        self.grid: list[list[Tile | None]] = [
            [None] * BOARD_SIZE for _ in range(BOARD_SIZE)
        ]
        self._placed_count: int = 0
        self._fingerprint_cache: tuple[tuple[str, bool] | None, ...] | None = None

    def copy(self) -> Board:
        clone = Board()
        clone.grid = [row[:] for row in self.grid]
        clone._placed_count = self._placed_count
        clone._fingerprint_cache = self._fingerprint_cache
        return clone

    def is_empty(self) -> bool:
        return self._placed_count == 0

    def tile_count(self) -> int:
        return self._placed_count

    def fingerprint(self) -> tuple[tuple[str, bool] | None, ...]:
        """Immutable snapshot of placed tiles for caching board-static generator work."""
        if self._fingerprint_cache is None:
            self._fingerprint_cache = tuple(
                (tile.letter, tile.is_blank) if (tile := self.grid[row][col]) is not None else None
                for row in range(BOARD_SIZE)
                for col in range(BOARD_SIZE)
            )
        return self._fingerprint_cache

    def _invalidate_fingerprint(self) -> None:
        self._fingerprint_cache = None

    def sync_placed_count(self) -> None:
        """Recompute after bulk grid edits (e.g. load from JSON)."""
        self._placed_count = sum(cell is not None for row in self.grid for cell in row)
        self._invalidate_fingerprint()

    def get(self, row: int, col: int) -> Tile | None:
        return self.grid[row][col]

    def place(self, row: int, col: int, tile: Tile) -> None:
        if self.grid[row][col] is not None:
            raise ValueError(f"square occupied: {row},{col}")
        self.grid[row][col] = tile
        self._placed_count += 1
        self._invalidate_fingerprint()

    def render(self) -> str:
        header = "    " + " ".join(chr(ord("A") + i) for i in range(BOARD_SIZE))
        lines = [header]
        for r in range(BOARD_SIZE):
            cells: list[str] = []
            for c in range(BOARD_SIZE):
                tile = self.grid[r][c]
                if tile is None:
                    if r == CENTER and c == CENTER:
                        cells.append("*")
                    else:
                        cells.append(_EMPTY_MARK[PREMIUMS[r][c]])
                else:
                    cells.append(tile.token())
            lines.append(f"{r + 1:2d}  " + " ".join(cells))
        return "\n".join(lines)
