"""Read Macondo NWL23.klv2 leave values (Kurnia Leave Values v2)."""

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
    """Macondo English mapping: blank=0, A=1 … Z=26; sorted with blanks first."""
    mapped: list[tuple[int, int]] = []
    for ch in letters:
        if ch == "?":
            mapped.append((0, 0))
        else:
            mapped.append((1, ord(ch.upper()) - ord("A") + 1))
    mapped.sort()
    return [tile for _, tile in mapped]


@lru_cache(maxsize=1)
def default_nwl23_klv2() -> KLV2 | None:
    if not DEFAULT_KLV2.is_file():
        return None
    return KLV2.from_path(DEFAULT_KLV2)


def nwl23_leave_value(letters: list[str]) -> float | None:
    klv = default_nwl23_klv2()
    if klv is None:
        return None
    return klv.leave_value_for_machine_letters(_letters_to_machine(letters))
