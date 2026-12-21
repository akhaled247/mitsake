import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays


WORDS = Lexicon(["AT", "TA", "AA", "ATE", "EAT", "TEA", "HAT", "CAT", "ACT", "THE", "HER", "HI"])

_BAI_OK = dict(
    rollout_depth=2,
    candidates=12,
    trials=256,
    candidate_pool="equity_score_union",
    search_depth2_allocator="serial_top_two_ids_gk16",
    rollout_depth_ms_cap=120000.0,
)


def _playable_game() -> Game:
    for seed in range(40):
        game = Game.new(WORDS, seed=seed)
        if generate_plays(game.board, game.racks[0], WORDS):
            return game
    raise AssertionError("no seed produced a root play")


def test_serial_bai_rejects_non_serial_12x256_court():
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=8,
            candidate_pool="equity_score_union",
            search_depth2_allocator="serial_top_two_ids_gk16",
        )
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(
            **_BAI_OK,
            search_parallel_rollouts=True,
        )
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, depth2_objective="win_prob")
    with pytest.raises(ValueError, match="depth-2 rollout requires|12x256"):
        SearchAgent(**_BAI_OK, reply_eval="max_equity")
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, bingo_quiescence_extension=True)
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, bingo_threat_extension=True)
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, lead_flip_extension=True)
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, match_margin_weight=1.0)
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, opponent_rack_model="observed_play_posterior")
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(**_BAI_OK, depth2_reply_topk=3)
    with pytest.raises(ValueError, match="12x256|depth2_reply_score_uniform"):
        SearchAgent(**_BAI_OK, depth2_reply_score_uniform=True)


def test_serial_bai_constructs_on_12x256_court():
    agent = SearchAgent(**_BAI_OK)
    assert agent.search_depth2_allocator == "serial_top_two_ids_gk16"
    assert (agent.candidates, agent.trials) == (12, 256)
    assert agent.rollout_depth_ms_cap == 120000.0


def test_serial_bai_rejects_6000ms_and_requires_exactly_120000ms_cap():
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=256,
            candidate_pool="equity_score_union",
            search_depth2_allocator="serial_top_two_ids_gk16",
            rollout_depth_ms_cap=6000.0,
        )
    with pytest.raises(ValueError, match="12x256"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=256,
            candidate_pool="equity_score_union",
            search_depth2_allocator="serial_top_two_ids_gk16",
        )


def test_default_search_agent_stays_uniform():
    agent = SearchAgent()
    assert agent.search_depth2_allocator == "uniform"
    assert agent.trials != 256 or agent.search_depth2_allocator == "uniform"


def test_serial_bai_requires_rust_at_choose_not_only_constructor(monkeypatch):
    agent = SearchAgent(seed=3, exact_endgame=False, **_BAI_OK)
    assert agent.search_depth2_allocator == "serial_top_two_ids_gk16"
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    assert not agent._rust_rollout_eligible()
    with pytest.raises(ValueError, match="rust depth-2 court"):
        agent.choose(_playable_game().public_view())
    assert agent.last_stats is None


def test_serial_bai_native_dispatch_requires_bai_telemetry():
    from scrabble_engine.native_bridge import _require_native_serial_bai

    class _BaiAgent:
        search_depth2_allocator = "serial_top_two_ids_gk16"

    class _UniformAgent:
        search_depth2_allocator = "uniform"

    class _Missing:
        pass

    class _Present:
        search_choose_depth2 = object()
        last_depth2_bai_telemetry = object()

    _require_native_serial_bai(_UniformAgent(), _Missing())
    _require_native_serial_bai(_BaiAgent(), _Present())
    with pytest.raises(ValueError, match="native Rust BAI"):
        _require_native_serial_bai(_BaiAgent(), _Missing())


def _fake_native_depth2_result(packed, rng_state):
    """Minimal `search_choose_depth2` tuple matching native_bridge unpacking."""
    candidate_visit_data = ([], [], 0.0, [], [], [], None)
    diagnostic_stage_times = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0, (0, 0), 0.0)
    cvar_diagnostics = (False, 0, False, diagnostic_stage_times)
    peg1 = (
        (0, 0, 0, 0, 0, False, 0.0, []),
        (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
        (0, 0),
        (0, 0, 0),
        (0, 0),
        cvar_diagnostics,
    )
    bingo_threat = (0, 0, 0, 0, 0, 0, [], [], [])
    rack_cv = ((0, 0.0, 0.0, 0.0), ([], 0))
    board_bingo = ([], 0, 0, 0, 0, 0.0, [], 0, 0.0, 0.0, rack_cv, bingo_threat)
    movegen_ctx = (0, 0, False, False, (0, 0, False))
    full_game = (0, 0, 0, 0, 0.0, 0.0)
    mccfr = (0, [], 0.0, 0, 0, False)
    ismcts = (0, [], [], 0.0, 0, 0, 0, 0, False)
    diagnostics = (board_bingo, movegen_ctx, (full_game, (mccfr, ismcts)))
    return (
        packed,
        rng_state,
        False,
        0,
        0,
        False,
        0.0,
        candidate_visit_data,
        0,
        0,
        diagnostics,
        peg1,
    )


def _patch_fake_native_depth2(monkeypatch, agent, telemetry):
    import scrabble_native

    packed = (0, "AT", 7, 7, "H", ((7, 7, 0, False),), ("AT",))
    rng_state = agent.rng.getstate()

    def fake_choose(*_args, **_kwargs):
        return _fake_native_depth2_result(packed, rng_state)

    monkeypatch.setattr(scrabble_native, "search_choose_depth2", fake_choose)
    monkeypatch.setattr(
        scrabble_native, "last_depth2_bai_telemetry", lambda: telemetry
    )
    monkeypatch.setattr(scrabble_native, "last_depth2_root_movegen_ms", lambda: 0.0)
    monkeypatch.setattr(
        scrabble_native, "last_depth2_cvar_diagnostics", lambda: (0, False, False)
    )


def test_serial_bai_fails_closed_on_absent_post_call_telemetry(monkeypatch):
    from scrabble_engine.native_bridge import native_search_choose_depth2
    from scrabble_engine.search_stats import SearchStats

    agent = SearchAgent(seed=3, exact_endgame=False, **_BAI_OK)
    stats = SearchStats()
    view = _playable_game().public_view()
    _patch_fake_native_depth2(monkeypatch, agent, (0, 0, 0, 0, 0))
    with pytest.raises(ValueError, match="valid native BAI telemetry"):
        native_search_choose_depth2(view, agent, stats=stats, trie_ensured=True)
    assert stats.bai_stop_reason == ""
    assert stats.root_generations == 0


def test_serial_bai_accepts_deadline_and_trial_error_telemetry(monkeypatch):
    from scrabble_engine.native_bridge import native_search_choose_depth2
    from scrabble_engine.search_stats import SearchStats

    agent = SearchAgent(seed=3, exact_endgame=False, **_BAI_OK)
    view = _playable_game().public_view()
    _patch_fake_native_depth2(monkeypatch, agent, (1536, 0, 0, 0, 3))
    stats = SearchStats()
    move = native_search_choose_depth2(view, agent, stats=stats, trie_ensured=True)
    assert move is not None
    assert stats.bai_stop_reason == "deadline"
    assert stats.bai_samples_folded == stats.bai_trials_full == 0

    _patch_fake_native_depth2(monkeypatch, agent, (10, 3, 3, 1, 3))
    stats = SearchStats()
    native_search_choose_depth2(view, agent, stats=stats, trie_ensured=True)
    assert stats.bai_stop_reason == "deadline"
    assert stats.bai_samples_folded == stats.bai_trials_full == 3
    assert stats.bai_trials_fallback == 1

    _patch_fake_native_depth2(monkeypatch, agent, (12, 0, 0, 0, 4))
    stats = SearchStats()
    native_search_choose_depth2(view, agent, stats=stats, trie_ensured=True)
    assert stats.bai_stop_reason == "trial_error"


def test_serial_bai_rejects_folded_full_mismatch(monkeypatch):
    from scrabble_engine.native_bridge import native_search_choose_depth2
    from scrabble_engine.search_stats import SearchStats

    agent = SearchAgent(seed=3, exact_endgame=False, **_BAI_OK)
    view = _playable_game().public_view()
    stats = SearchStats()
    _patch_fake_native_depth2(monkeypatch, agent, (10, 3, 5, 0, 3))
    with pytest.raises(ValueError, match="valid native BAI telemetry"):
        native_search_choose_depth2(view, agent, stats=stats, trie_ensured=True)


def test_uniform_allocator_still_allows_zero_bai_telemetry(monkeypatch):
    from scrabble_engine.native_bridge import native_search_choose_depth2
    from scrabble_engine.search_stats import SearchStats

    agent = SearchAgent(seed=3, exact_endgame=False, rollout_depth=2)
    view = _playable_game().public_view()
    stats = SearchStats()
    _patch_fake_native_depth2(monkeypatch, agent, (0, 0, 0, 0, 0))
    move = native_search_choose_depth2(view, agent, stats=stats, trie_ensured=True)
    assert move is not None
    assert stats.bai_stop_reason == ""


def test_native_bridge_passes_fixed_root_keys_in_final_positional_slot(monkeypatch):
    from scrabble_engine.native_bridge import native_search_choose_depth2
    from scrabble_engine.search_stats import SearchStats

    keys = [[(7, 7, 0, False), (7, 8, 19, False)], [(7, 6, 19, False), (7, 7, 0, False)]]
    agent = SearchAgent(seed=3, exact_endgame=False, **_BAI_OK)
    agent.diagnostic_fixed_root_keys = keys
    captured = {}

    def fake_choose(*args, **kwargs):
        captured["args"] = args
        captured["kwargs"] = kwargs
        return _fake_native_depth2_result(
            (0, "AT", 7, 7, "H", ((7, 7, 0, False),), ("AT",)),
            agent.rng.getstate(),
        )

    import scrabble_native

    monkeypatch.setattr(scrabble_native, "search_choose_depth2", fake_choose)
    monkeypatch.setattr(
        scrabble_native, "last_depth2_bai_telemetry", lambda: (1536, 1536, 1536, 0, 1)
    )
    monkeypatch.setattr(scrabble_native, "last_depth2_root_movegen_ms", lambda: 0.0)
    monkeypatch.setattr(
        scrabble_native, "last_depth2_cvar_diagnostics", lambda: (0, False, False)
    )
    view = _playable_game().public_view()
    native_search_choose_depth2(view, agent, stats=SearchStats(), trie_ensured=True)
    assert captured["kwargs"] == {}
    args = captured["args"]
    assert args[-1] == keys
    assert args[-2] is False
    agent.search_depth2_symmetric_root_support = True
    native_search_choose_depth2(view, agent, stats=SearchStats(), trie_ensured=True)
    flipped = captured["args"]
    assert flipped[-1] == keys
    assert flipped[-3] is True
    assert flipped[-2] is False
    assert len(flipped) == len(args)

    agent.diagnostic_fixed_root_keys = None
    native_search_choose_depth2(view, agent, stats=SearchStats(), trie_ensured=True)
    assert captured["args"][-1] is None
    assert captured["args"][-3] is True
    assert captured["args"][-2] is False


def test_serial_bai_deadline_returns_legal_incumbent_without_folding_incomplete(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=1212,
        exact_endgame=False,
        **_BAI_OK,
    )
    agent.rollout_depth_ms_cap = 0.001
    move = agent.choose(_playable_game().public_view())
    assert move is not None
    stats = agent.last_stats
    assert stats is not None
    assert stats.bai_stop_reason == "deadline"
    assert stats.bai_stop_reason != "trial_error"
    assert stats.depth2_cap_hit
    assert stats.bai_samples_folded == stats.bai_trials_full
    assert stats.bai_samples_folded == stats.depth2_trials_full
    assert stats.depth2_trials_fallback_depth1 == 0
