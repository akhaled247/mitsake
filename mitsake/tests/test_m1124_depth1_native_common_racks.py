"""M1124 direct common-world sampling on the production depth-one path."""

import pytest

pytest.importorskip("scrabble_native")


def _opening():
    from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
    from scrabble_engine.repo_layout import AI_VAULT_ROOT
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(
        AI_VAULT_ROOT / "experiments" / "sample_opening.json", lex
    )
    return game


def _agent(seed: int, paired: bool):
    from scrabble_engine.agents import SearchAgent

    return SearchAgent(
        seed=seed,
        candidates=4,
        trials=2,
        rollout_depth=1,
        rollout_depth_ms_cap=5000.0,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=0.0,
        exact_endgame=False,
        candidate_pool="equity",
        pair_trial_samples=paired,
    )


def test_pair_trial_depth1_reaches_lightweight_native_search(monkeypatch):
    import scrabble_native
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import generate_plays

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _opening()
    view = game.public_view()
    original = scrabble_native.search_choose
    observed = []

    def capture(*args, **kwargs):
        result = original(*args, **kwargs)
        observed.append({"paired": kwargs.get("pair_trial_samples"), "completed": result[2],
                         "estimates": len(result[3]), "selected": result[4]})
        return result

    monkeypatch.setattr(scrabble_native, "search_choose", capture)
    agent = _agent(11240001, True)

    move = agent.choose(view)

    assert agent._rust_rollout_eligible()
    assert len(observed) == 1
    assert observed[0]["paired"] is True
    assert observed[0]["completed"] == 8
    assert observed[0]["estimates"] == 4
    assert 0 <= observed[0]["selected"] < 4
    assert move is not None
    assert move.placement_key() in {candidate.placement_key() for candidate in generate_plays(view.board, view.rack, view.lexicon)}
    assert agent.last_stats is not None
    assert agent.last_stats.simulations == 8


def test_pair_sampling_disabled_preserves_deterministic_action():
    import os
    from scrabble_engine.moves import notation

    os.environ["SCRABBLE_ENGINE"] = "rust"
    game = _opening()
    view = game.public_view()
    baseline = _agent(11240007, False).choose(view)
    explicit_off = _agent(11240007, False).choose(view)
    assert notation(view.board, baseline) == notation(view.board, explicit_off)


def test_five_common_trials_complete_within_preregistered_clock():
    import os
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_rank_search_candidates

    os.environ["SCRABBLE_ENGINE"] = "rust"
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    frozen = __import__("json").loads(
        (root.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
         / "M1124_frozen_actions.json").read_text(encoding="utf-8")
    )
    raw = frozen["selected"][0]["view"]
    player = int(raw.get("player", raw.get("actor_seat", 0)))
    scores = raw["scores"]
    lexicon = get_cached_lexicon(default_lexicon_path())
    view = deserialize_view({
        "board": [[None if cell == "." or cell is None else cell for cell in line]
                  for line in raw["board"]],
        "rack": list(raw["rack"]),
        "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": [scores[player], scores[1 - player]],
        "player": 0,
        "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }, lexicon)
    native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    agent = SearchAgent(
        seed=11250001,
        candidates=6,
        trials=5,
        rollout_depth=1,
        rollout_depth_ms_cap=1200.0,
        total_decision_deadline_ms=1200.0,
        search_decision_deadline_reserve_ms=0.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        pair_trial_samples=True,
    )

    move = agent.choose(view)

    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.simulations == 30
    assert move.placement_key() in {candidate.placement_key() for candidate in generate_plays(view.board, view.rack, view.lexicon)}
