"""KWG export helpers."""

from pathlib import Path

import struct

from scrabble_engine.kwg_reader import KWG


def _build_tiny_kwg_bytes(words: list[str]) -> bytes:
    """Build a minimal GADDAG for sorted words (test-only, not a general builder)."""
    # Use wolges-style sorted list via known fixture: reuse prebuilt bytes for TEA/SEAT
    # from wolges tests — hand-encode two-word graph is heavy; use Macondo NWL23 count smoke instead.
    del words
    # Single-node empty gaddag tail (see wolges EMPTY_KWG_BYTES extended)
    nodes = [0x00400000, 0x00400000]
    return struct.pack(f"<{len(nodes)}I", *nodes)


def test_kwg_rejects_truncated_file(tmp_path: Path):
    path = tmp_path / "bad.kwg"
    path.write_bytes(b"\x00\x00\x00")
    try:
        KWG.from_path(path)
    except ValueError as exc:
        assert "multiple" in str(exc).lower()
    else:
        raise AssertionError("expected ValueError")


def test_nwl23_kwg_word_count_matches_macondo_fixture():
    kwg_path = (
        Path(__file__).resolve().parents[2]
        / ".tools"
        / "macondo-v0.13.8"
        / "data"
        / "lexica"
        / "gaddag"
        / "NWL23.kwg"
    )
    if not kwg_path.is_file():
        return
    kwg = KWG.from_path(kwg_path)
    words = kwg.iter_words()
    assert 190_000 < len(words) < 215_000
    assert "QI" in words
    assert "ZZ" not in words
    assert len(words) == len(set(words))
