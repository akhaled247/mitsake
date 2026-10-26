"""EX-147 parity harness unit tests (no Macondo subprocess)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

from scrabble_engine.cgp_parity_audit import audit_public_view, loss_seeds_from_panel_json
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.moves import generate_plays, notation

ROOT = Path(__file__).resolve().parents[1]
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def test_loss_seeds_from_ex146_json():
    path = AI_VAULT_ROOT / "experiments/bench-external/EX-146_nwl23_level5_amend_20263011_20games.json"
    seeds = loss_seeds_from_panel_json(path, max_games=3)
    assert seeds
    assert all(isinstance(s, int) for s in seeds)


def test_audit_public_view_self_consistent_when_macondo_matches_top():
    lexicon = load_wordlist(default_lexicon_path())
    game = Game.load(str(OPENING), lexicon)
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, lexicon)
    assert plays
    top = _rank_search_candidates(plays, view, candidates=1, candidate_pool="equity")[0]
    mac_line = notation(view.board, top)
    summary = audit_public_view(view, [mac_line])
    assert summary["top_equity_matches_macondo_rank1"]
    assert summary["our_move_count"] >= summary["macondo_gen_count"]
