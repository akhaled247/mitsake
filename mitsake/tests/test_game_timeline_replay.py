"""M-145: panel resolution and phase heuristic (no Macondo)."""

from scrabble_engine.repo_layout import AI_VAULT_ROOT
from pathlib import Path

from scrabble_engine.agents import SearchAgent, SearchStats
from scripts.game_timeline_replay import (
    _phase_heuristic,
    _stats_record,
    resolve_panel_game,
    seeds_from_panel_json,
)

ROOT = Path(__file__).resolve().parents[1]
PANEL = AI_VAULT_ROOT / "experiments/bench-external/EX-196_confirm_20263571_10games.json"


def test_seeds_from_ex196_confirm_panel():
    seeds = seeds_from_panel_json(PANEL)
    assert seeds[0] == 20263571
    assert len(seeds) == 10


def test_resolve_panel_game_by_seed():
    import json

    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    row, opponent = resolve_panel_game(panel, seed=20263572, game_index=None)
    assert int(row["seed"]) == 20263572
    assert opponent == "macondo-simming"


def test_phase_heuristic():
    assert _phase_heuristic(2, 80, None) == "opening"
    assert _phase_heuristic(15, 40, None) == "midgame"
    assert _phase_heuristic(20, 8, None) == "late"
    assert _phase_heuristic(10, 50, "playout") == "late"


def test_stats_record_mechanism_knobs_m163():
    agent = SearchAgent(
        rollout_depth=2,
        match_margin_weight=0.05,
        depth2_trial_rebalance_top_k=4,
    )
    agent.last_stats = SearchStats(candidates=12, trials=8, depth2_cap_hit=True)
    rec = _stats_record(agent)
    assert rec["match_margin_weight"] == 0.05
    assert rec["depth2_trial_rebalance_top_k"] == 4
    assert rec["depth2_cap_hit"] is True
