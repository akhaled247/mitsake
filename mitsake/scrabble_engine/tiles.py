"""English tile values, distribution, and tile identity."""

from __future__ import annotations

from dataclasses import dataclass

# Face values. Blanks score 0 regardless of the letter they stand for.
LETTER_VALUES: dict[str, int] = {
    "A": 1, "B": 3, "C": 3, "D": 2, "E": 1, "F": 4, "G": 2, "H": 4, "I": 1,
    "J": 8, "K": 5, "L": 1, "M": 3, "N": 1, "O": 1, "P": 3, "Q": 10, "R": 1,
    "S": 1, "T": 1, "U": 1, "V": 4, "W": 4, "X": 8, "Y": 4, "Z": 10,
}

# Standard English 100-tile set, including two blanks.
DISTRIBUTION: dict[str, int] = {
    "A": 9, "B": 2, "C": 2, "D": 4, "E": 12, "F": 2, "G": 3, "H": 2, "I": 9,
    "J": 1, "K": 1, "L": 4, "M": 2, "N": 6, "O": 8, "P": 2, "Q": 1, "R": 6,
    "S": 4, "T": 6, "U": 4, "V": 2, "W": 2, "X": 1, "Y": 2, "Z": 1, "?": 2,
}

LETTERS: str = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
RACK_SIZE: int = 7
BINGO_BONUS: int = 50
EXCHANGE_MIN_BAG: int = 7
ZERO_TURNS_TO_END: int = 6
BOARD_SIZE: int = 15
CENTER: int = 7

assert sum(DISTRIBUTION.values()) == 100
assert set(LETTER_VALUES) == set(LETTERS)


def face_value(letter: str, is_blank: bool) -> int:
    if is_blank:
        return 0
    return LETTER_VALUES[letter]


@dataclass(frozen=True, slots=True)
class Tile:
    """A physical tile.

    Rack blanks use letter='?' and is_blank=True.
    A blank that has been placed uses its designated letter and is_blank=True.
    """

    letter: str
    is_blank: bool = False

    def __post_init__(self) -> None:
        if self.is_blank:
            if self.letter != "?" and self.letter not in LETTER_VALUES:
                raise ValueError(f"bad blank designation: {self.letter}")
        elif self.letter not in LETTER_VALUES:
            raise ValueError(f"bad tile letter: {self.letter}")

    @property
    def value(self) -> int:
        return face_value(self.letter, self.is_blank)

    @property
    def sort_key(self) -> tuple[int, str]:
        if self.is_blank and self.letter == "?":
            return (1, "?")
        return (0, self.letter)

    def token(self) -> str:
        if self.is_blank and self.letter == "?":
            return "?"
        if self.is_blank:
            return self.letter.lower()
        return self.letter


def make_bag() -> list[Tile]:
    bag: list[Tile] = []
    for letter, count in DISTRIBUTION.items():
        blank = letter == "?"
        for _ in range(count):
            bag.append(Tile("?" if blank else letter, blank))
    return bag


def rack_token(tiles: list[Tile] | tuple[Tile, ...]) -> str:
    return "".join(t.token() for t in sorted(tiles, key=lambda t: t.sort_key))
