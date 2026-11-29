"""NWL23.klv2 leave parity (Macondo equity calculator fixtures)."""

import pytest

from scrabble_engine.evaluate import leave_value
from scrabble_engine.klv2_reader import KLV2, configured_klv2_path


@pytest.fixture(scope="module")
def klv2() -> KLV2:
    path = configured_klv2_path()
    if not path.is_file():
        pytest.skip("configured NWL23.klv2 table is not available locally")
    return KLV2.from_path(path)


def test_macondo_nwl23_leave_fixtures(klv2: KLV2):
    cases = [
        ("?", 28.6560001373291),
        ("Q", -6.289999961853027),
        ("?I", 27.726999282836914),
        ("AEINST", 33.792999267578125),
        ("HMRRSS", -4.744999885559082),
    ]
    for rack, expected in cases:
        letters = ["?" if ch == "?" else ch for ch in rack]
        assert leave_value(letters, lexicon_name="nwl23") == pytest.approx(expected, rel=0, abs=1e-4)


def test_empty_rack_zero():
    assert leave_value([]) == 0.0
