"""Macondo NWL23.klv2 leave values (product default lexicon)."""

from __future__ import annotations

import struct
from functools import lru_cache
from pathlib import Path

from .kwg_reader import KWG

DEFAULT_KLV2 = (
    Path(__file__).resolve().parents[2]
    / ".tools"
    / "macondo-v0.13.8"
    / "data"
    / "lexica"
    / "gaddag"
    / "NWL23.klv2"
)

_NWL23_STEMS = frozenset({"nwl23", "nwl2023"})


class KLV2:
    def __init__(self, kwg: KWG, leave_values: list[float]) -> None:
        self._kwg = kwg
        self._leave_values = leave_values
        self._word_counts = kwg.count_words_alloc()

    @classmethod
    def from_path(cls, path: Path | str) -> KLV2:
        data = Path(path).read_bytes()
        offset = 0
        kwg_size = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        kwg_bytes = data[offset : offset + kwg_size * 4]
        offset += kwg_size * 4
        num_leaves = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        raw = struct.unpack_from(f"<{num_leaves}f", data, offset)
        kwg = KWG(list(struct.unpack(f"<{kwg_size}I", kwg_bytes)))
        return cls(kwg, [float(v) for v in raw])

    def leave_value_for_machine_letters(self, letters: list[int]) -> float:
        if not letters:
            return 0.0
        idx = self._kwg.word_index_of(self._word_counts, letters)
        if idx < 0 or idx >= len(self._leave_values):
            return 0.0
        return self._leave_values[idx]


def _letters_to_machine(letters: list[str]) -> list[int]:
    mapped: list[tuple[int, int]] = []
    for ch in letters:
        if ch == "?":
            mapped.append((0, 0))
        else:
            mapped.append((1, ord(ch.upper()) - ord("A") + 1))
    mapped.sort()
    return [tile for _, tile in mapped]


@lru_cache(maxsize=1)
def _default_klv2() -> KLV2 | None:
    if not DEFAULT_KLV2.is_file():
        return None
    return KLV2.from_path(DEFAULT_KLV2)


def lexicon_uses_klv2(lexicon_name: str | None) -> bool:
    """True when this lexicon should use vendored NWL23.klv2 (not TILE_LEAVE placeholders)."""
    stem = (lexicon_name or "").strip().lower()
    return stem in _NWL23_STEMS and _default_klv2() is not None


def klv2_leave(letters: list[str], *, lexicon_name: str | None) -> float | None:
    if not lexicon_uses_klv2(lexicon_name):
        return None
    klv = _default_klv2()
    if klv is None:
        return None
    return klv.leave_value_for_machine_letters(_letters_to_machine(letters))


def export_klv2_for_native() -> tuple[list[int], list[float]] | None:
    klv = _default_klv2()
    if klv is None:
        return None
    return klv._kwg.nodes, klv._leave_values


def ensure_rust_klv2(lexicon_name: str | None) -> bool:
    """Load NWL23.klv2 into scrabble_native when the active lexicon needs it."""
    if not lexicon_uses_klv2(lexicon_name):
        return False
    payload = export_klv2_for_native()
    if payload is None:
        return False
    import scrabble_native

    if not hasattr(scrabble_native, "init_nwl23_klv2"):
        return False
    nodes, leaves = payload
    scrabble_native.init_nwl23_klv2(nodes, leaves)
    loaded = getattr(scrabble_native, "nwl23_klv2_loaded", None)
    return bool(loaded()) if callable(loaded) else False
