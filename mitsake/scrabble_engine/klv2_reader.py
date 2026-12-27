"""Macondo NWL23.klv2 leave values (product default lexicon)."""

from __future__ import annotations

import math
import os
import struct
from functools import lru_cache
from pathlib import Path
from threading import RLock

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
_RUST_KLV2_SIGNATURE: tuple[str, int, int, int, int] | None = None
# The native tables are process globals. Hold this same lock from selection
# through the final use of the table, including retrieval of diagnostics.
NATIVE_STATE_LOCK = RLock()


def native_generations(module) -> tuple[int, int, int, int]:
    generations = getattr(module, "asset_generations", None)
    return generations() if callable(generations) else (0, 0, 0, 0)


def _leave_counts(kwg: KWG) -> list[int]:
    """Rank suffixes reachable from the retained-leave DAWG.

    Siblings may be in frequency order. Enforce unique labels within each
    run, sorted tiles along each path and a maximum of six retained tiles.
    This also bounds recursion for corrupt graphs, including cycles.
    """
    nodes = kwg.nodes
    counts = [0] * len(nodes)
    checked = set()

    def visit(start: int, minimum: int, remaining: int) -> None:
        if not remaining:
            raise ValueError("KLV2 path too long or cyclic")
        if (start, minimum, remaining) in checked:
            return
        p = start
        labels = set()
        while True:
            node = nodes[p]
            face = node >> 24
            if not minimum <= face <= 26 or face in labels:
                raise ValueError("invalid KLV2 machine letters")
            labels.add(face)
            child = kwg._arc(node)
            if child:
                visit(child, face, remaining - 1)
            if kwg._is_end(node):
                break
            p += 1
        count = 0
        for i in range(p, start - 1, -1):
            node = nodes[i]
            count += int(kwg._accepts(node)) + counts[kwg._arc(node)]
            counts[i] = count
        checked.add((start, minimum, remaining))

    root = kwg.dawg_root()
    if not root:
        raise ValueError("KLV2 has no leave root")
    visit(root, 0, 6)
    return counts


class KLV2:
    def __init__(self, kwg: KWG, leave_values: list[float]) -> None:
        self._kwg = kwg
        self._leave_values = leave_values
        self._word_counts = _leave_counts(kwg)
        if not leave_values or len(leave_values) != self._word_counts[kwg.dawg_root()]:
            raise ValueError("KLV2 leave count does not match graph")
        if not all(map(math.isfinite, leave_values)):
            raise ValueError("KLV2 contains a non-finite value")

    @classmethod
    def from_path(cls, path: Path | str) -> KLV2:
        data = Path(path).read_bytes()
        if len(data) < 8:
            raise ValueError("truncated KLV2 header")
        offset = 0
        kwg_size = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        if 8 + 4 * kwg_size > len(data):
            raise ValueError("truncated KLV2 graph")
        kwg_bytes = data[offset : offset + kwg_size * 4]
        offset += kwg_size * 4
        num_leaves = struct.unpack_from("<I", data, offset)[0]
        offset += 4
        if offset + 4 * num_leaves != len(data):
            raise ValueError("KLV2 payload length mismatch")
        raw = struct.unpack_from(f"<{num_leaves}f", data, offset)
        kwg = KWG(list(struct.unpack(f"<{kwg_size}I", kwg_bytes)))
        return cls(kwg, [float(v) for v in raw])

    def leave_value_for_machine_letters(self, letters: list[int]) -> float | None:
        if not letters:
            return 0.0
        idx = self._kwg.word_index_of(self._word_counts, letters)
        if idx < 0 or idx >= len(self._leave_values):
            return None
        return self._leave_values[idx]


def _letters_to_machine(letters: list[str]) -> list[int]:
    mapped: list[tuple[int, int]] = []
    for ch in letters:
        if ch == "?":
            mapped.append((0, 0))
        else:
            if len(ch) != 1 or ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
                raise ValueError("expected A-Z or ? for retained leave")
            mapped.append((1, ord(ch) - ord("A") + 1))
    mapped.sort()
    return [tile for _, tile in mapped]


@lru_cache(maxsize=4)
def _load_klv2(path: str, _size: int, _mtime_ns: int, _inode: int = 0) -> KLV2 | None:
    klv2_path = Path(path)
    if not klv2_path.is_file():
        return None
    return KLV2.from_path(klv2_path)


def configured_klv2_path() -> Path:
    """Return the configured local table path, without bundling or downloading it."""
    configured = os.environ.get("MITSAKE_NWL23_KLV2_PATH")
    path = Path(configured).expanduser() if configured else DEFAULT_KLV2
    return path.resolve()


def _default_klv2() -> KLV2 | None:
    path = configured_klv2_path()
    try:
        stat = path.stat()
    except OSError:
        return None
    return _load_klv2(str(path), stat.st_size, stat.st_mtime_ns, stat.st_ino)


def lexicon_uses_klv2(lexicon_name: str | None) -> bool:
    """True when this lexicon should use vendored NWL23.klv2 (not TILE_LEAVE placeholders)."""
    return _is_nwl23_lexicon(lexicon_name) and _default_klv2() is not None


def _is_nwl23_lexicon(lexicon_name: str | None) -> bool:
    return (lexicon_name or "").strip().lower() in _NWL23_STEMS


def klv2_leave(letters: list[str], *, lexicon_name: str | None) -> float | None:
    if not _is_nwl23_lexicon(lexicon_name):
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
    global _RUST_KLV2_SIGNATURE
    if (lexicon_name or "").strip().lower() not in _NWL23_STEMS:
        return False

    with NATIVE_STATE_LOCK:
        import scrabble_native

        if not hasattr(scrabble_native, "init_nwl23_klv2"):
            return False

        path = configured_klv2_path()
        try:
            stat = path.stat()
        except OSError:
            return False
        signature = (str(path), stat.st_size, stat.st_mtime_ns, stat.st_ino)
        loaded = getattr(scrabble_native, "nwl23_klv2_loaded", None)
        if (
            (*signature, native_generations(scrabble_native)[1]) == _RUST_KLV2_SIGNATURE
            and callable(loaded)
            and loaded()
        ):
            return True

        klv = _load_klv2(str(path), stat.st_size, stat.st_mtime_ns, stat.st_ino)
        if klv is None:
            return False
        scrabble_native.init_nwl23_klv2(klv._kwg.nodes, klv._leave_values)
        is_loaded = bool(loaded()) if callable(loaded) else False
        _RUST_KLV2_SIGNATURE = (
            (*signature, native_generations(scrabble_native)[1]) if is_loaded else None
        )
        return is_loaded
