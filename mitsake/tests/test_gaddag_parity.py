"""M-187: Rust GADDAG list_plays_kwg parity vs Python generate_plays."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

import pytest

from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_list_plays_kwg
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEX = default_lexicon_path()
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
NWL23_KWG = (
    ROOT.parent
    / ".tools"
    / "macondo-v0.13.8"
    / "data"
    / "lexica"
    / "gaddag"
    / "NWL23.kwg"
)


def _keys(plays):
    return sorted(p.placement_key() for p in plays)


def _parity(board, rack, lexicon, *, kwg_path: Path):
    py = generate_plays(board, rack, lexicon)
    rust = native_list_plays_kwg(board, rack, lexicon, kwg_path=kwg_path)
    assert _keys(py) == _keys(rust)
    assert {p.score for p in py} == {p.score for p in rust}


@pytest.mark.skipif(not NWL23_KWG.is_file(), reason="NWL23.kwg not vendored")
def test_after_greedy_opening_crowded():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    _parity(view.board, view.rack, lexicon, kwg_path=NWL23_KWG)


