"""Minimal KWG (Kurnia Word Graph) reader for lexicon export.

Bit layout matches Macondo / word-golib (22-bit arc, GADDAG root at node 1).
"""

from __future__ import annotations

import struct
from pathlib import Path

ARC_MASK = 0x3fffff
IS_END = 0x400000
ACCEPTS = 0x800000


class KWG:
    def __init__(self, nodes: list[int]) -> None:
        if len(nodes) < 2:
            raise ValueError("KWG too small")
        self.nodes = nodes
        max_arc = max(n & ARC_MASK for n in nodes)
        if max_arc >= len(nodes):
            raise ValueError(f"KWG arc {max_arc} out of range ({len(nodes)} nodes)")
        if not (nodes[-1] & IS_END):
            raise ValueError("KWG last node must end its run")

    @classmethod
    def from_path(cls, path: Path | str) -> KWG:
        data = Path(path).read_bytes()
        if len(data) % 4 != 0:
            raise ValueError(f"KWG size {len(data)} is not a multiple of 4")
        count = len(data) // 4
        nodes = list(struct.unpack(f"<{count}I", data))
        return cls(nodes)

    @staticmethod
    def _tile(node: int) -> int:
        return node >> 24

    @staticmethod
    def _arc(node: int) -> int:
        return node & ARC_MASK

    @staticmethod
    def _is_end(node: int) -> bool:
        return bool(node & IS_END)

    @staticmethod
    def _accepts(node: int) -> bool:
        return bool(node & ACCEPTS)

    def gaddag_root(self) -> int:
        return self._arc(self.nodes[1])

    def dawg_root(self) -> int:
        return self._arc(self.nodes[0])

    def count_words_alloc(self) -> list[int]:
        word_counts = [0] * len(self.nodes)
        for p in range(len(self.nodes) - 1, -1, -1):
            self._count_words_at(word_counts, p)
        return word_counts

    def _count_words_at(self, word_counts: list[int], p: int) -> int:
        if word_counts[p] == 0xFFFFFFFF:
            raise ValueError(f"KWG loop at node {p}")
        if word_counts[p] != 0:
            return word_counts[p]
        word_counts[p] = 0xFFFFFFFF
        node = self.nodes[p]
        total = int(self._accepts(node))
        arc = self._arc(node)
        if arc:
            total += self._count_words_at(word_counts, arc)
        if not self._is_end(node):
            total += self._count_words_at(word_counts, p + 1)
        word_counts[p] = total
        return total

    def word_at_index(self, word_counts: list[int], root: int, idx: int) -> str:
        tiles: list[int] = []

        def out(tile: int) -> None:
            tiles.append(tile)

        self._get_word_by_index(word_counts, root, idx, out)
        return _tiles_to_word(tiles)

    def _get_word_by_index(
        self,
        word_counts: list[int],
        p: int,
        idx: int,
        out,
    ) -> None:
        node = self.nodes[p]
        while not (idx == 0 and self._accepts(node)):
            words_here = (
                word_counts[p]
                if self._is_end(node)
                else word_counts[p] - word_counts[p + 1]
            )
            if idx < words_here:
                idx -= int(self._accepts(node))
                out(self._tile(node))
                p = self._arc(node)
            else:
                idx -= words_here
                if self._is_end(node):
                    raise IndexError("word index past end of lexicon")
                p += 1
            node = self.nodes[p]
        out(self._tile(node))

    def iter_words(self) -> list[str]:
        """Unique tournament words (DAWG root), not GADDAG paths."""
        counts = self.count_words_alloc()
        root = self.dawg_root()
        total = counts[root]
        return [self.word_at_index(counts, root, i) for i in range(total)]

    def word_index_of(self, word_counts: list[int], letters: list[int]) -> int:
        """Machine-letter leave index into parallel leave-value table (sorted rack)."""
        if not letters:
            return -1
        p = self.dawg_root()
        idx = 0
        lidx = 0
        while p != 0:
            idx += word_counts[p]
            nodes = self.nodes
            while self._tile(nodes[p]) != letters[lidx]:
                if self._is_end(nodes[p]):
                    return -1
                p += 1
            idx -= word_counts[p]
            lidx += 1
            if lidx > len(letters) - 1:
                if self._accepts(nodes[p]):
                    return idx
                return -1
            if self._accepts(nodes[p]):
                idx += 1
            p = self._arc(nodes[p])
        return -1


def _tiles_to_word(tiles: list[int]) -> str:
    letters: list[str] = []
    for tile in tiles:
        if tile == 0:
            continue
        if not 1 <= tile <= 26:
            raise ValueError(f"unexpected machine tile {tile}")
        letters.append(chr(ord("A") + tile - 1))
    return "".join(letters)
