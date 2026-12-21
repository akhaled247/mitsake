"""Focused tests for the MAGPIE bag-cycle equal-work diagnostic.

Does not run --execute, matches, benchmarks, or official seeds.
"""

from __future__ import annotations

import inspect
import math
import random
import time
from pathlib import Path

import pytest

from scripts import magpie_bag_cycle_equal_work_profile as magpie
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    _ensure_trie,
    _rack_counts,
    native_list_plays,
    pack_board_cells,
)
from scrabble_engine.tiles import LETTERS


def test_attempt_seeds_are_disjoint_from_named_collisions():
    assert magpie.ATTEMPT_SEEDS == tuple(range(12_110_101, 12_110_141))
    assert set(magpie.ATTEMPT_SEEDS).isdisjoint(range(7_520_001, 7_520_005))
    assert set(magpie.ATTEMPT_SEEDS).isdisjoint(range(91_700_101, 91_700_113))
    assert set(magpie.ATTEMPT_SEEDS).isdisjoint(range(96_000_101, 96_000_121))
    assert set(magpie.ATTEMPT_SEEDS).isdisjoint(range(96_100_101, 96_100_121))
    assert set(magpie.ATTEMPT_SEEDS).isdisjoint(range(2_860_101, 2_860_111))
    assert 3_960_001 not in magpie.ATTEMPT_SEEDS
    assert 20_299_175 not in magpie.ATTEMPT_SEEDS
    assert magpie.seed_exclusion_errors() == []


def test_cli_default_is_validate_only(monkeypatch):
    called = []

    def fake_validate():
        called.append("validate")
        return {"validate_only": True, "wrote_artifacts": False}

    def fake_execute():
        called.append("execute")
        raise AssertionError("execute must not run by default")

    monkeypatch.setattr(magpie, "validate_only", fake_validate)
    monkeypatch.setattr(magpie, "execute", fake_execute)
    assert magpie.main([]) == 0
    assert called == ["validate"]


def test_cli_refuses_execute_when_validate_only_also_set():
    assert magpie.main(["--validate-only", "--execute"]) == 2


@pytest.mark.parametrize("preexist_sentinel", [False, True])
def test_validate_only_leaves_output_paths_untouched(monkeypatch, tmp_path, preexist_sentinel):
    calls: list[str] = []

    def boom(*_args, **_kwargs):
        calls.append("choose")
        raise AssertionError("choose must not run during validate-only")

    jsonl = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.jsonl"
    md_out = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.md"
    sentinel = b"magpie-validate-only-sentinel-do-not-overwrite\n"
    if preexist_sentinel:
        jsonl.write_bytes(sentinel)
        md_out.write_bytes(sentinel)

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent.choose", boom)
    monkeypatch.setattr("scrabble_engine.agents.GreedyAgent.choose", boom)
    monkeypatch.setattr(magpie, "JSONL_OUT", jsonl)
    monkeypatch.setattr(magpie, "MD_OUT", md_out)
    payload = magpie.validate_only()
    assert calls == []
    assert payload["validate_only"] is True
    assert payload["wrote_artifacts"] is False
    assert payload["choose_invoked"] is False
    assert payload["official_seed_20299175_used"] is False
    if preexist_sentinel:
        assert jsonl.read_bytes() == sentinel
        assert md_out.read_bytes() == sentinel
    else:
        assert not jsonl.exists()
        assert not md_out.exists()


def test_rack_multiplicity_conservation():
    pool = ["A", "A", "B", "C", "D", "E", "F", "G", "?"]
    assert magpie.is_submultiset(["A", "B", "C", "D", "E", "F", "G"], pool)
    assert magpie.is_submultiset(["A", "A", "B", "C", "D", "E", "F"], pool)
    assert not magpie.is_submultiset(["A", "A", "A", "B", "C", "D", "E"], pool)
    assert not magpie.is_submultiset(["Z", "A", "B", "C", "D", "E", "F"], pool)
    residual = magpie.residual_draw_order(pool, ["A", "B", "C", "D", "E", "F", "G"])
    assert residual == ["?", "A"]
    assert magpie.tile_sort_key("?") < magpie.tile_sort_key("A")


def test_exact_eight_vs_eight_completed_evaluation_accounting():
    assert magpie.EVALS_PER_CANDIDATE == 8
    assert magpie.CANDIDATE_WIDTH == 8
    assert magpie.EVALS_PER_BLOCK == 64
    assert magpie.CYCLES_PER_REPLICATE * magpie.R_CYCLES == magpie.EVALS_PER_CANDIDATE
    rng = random.Random(1)
    pool = list("ABCDEFGHIJ")
    iid_tokens, _ = magpie.iid_identity_racks(pool, rng, magpie.EVALS_PER_CANDIDATE)
    rng = random.Random(2)
    cycle_tokens: list[list[str]] = []
    for _ in range(magpie.CYCLES_PER_REPLICATE):
        tokens, _ids = magpie.bag_cycle_identity_racks(pool, rng)
        assert len(tokens) == magpie.R_CYCLES
        cycle_tokens.extend(tokens)
    assert len(iid_tokens) == 8
    assert len(cycle_tokens) == 8
    completed = magpie.CANDIDATE_WIDTH * len(iid_tokens)
    assert completed == magpie.EVALS_PER_BLOCK
    assert magpie.CANDIDATE_WIDTH * len(cycle_tokens) == magpie.EVALS_PER_BLOCK


def test_each_bag_cycle_tile_appearance_counts():
    for u in range(magpie.U_MIN, magpie.U_MAX + 1):
        pool = [chr(ord("A") + i) for i in range(u)]
        rng = random.Random(u)
        tokens, ids = magpie.bag_cycle_identity_racks(pool, rng)
        appearances = magpie.cycle_physical_appearances(u, ids)
        assert magpie.cycle_coverage_ok(u, appearances)
        assert sum(appearances) == 14
        assert appearances.count(2) == 14 - u
        assert appearances.count(1) == 2 * u - 14
        assert min(appearances) >= 1
        assert max(appearances) <= 2
        flat = [tile for rack in tokens for tile in rack]
        assert set(flat) <= set(pool)
        assert len(flat) == 14


def test_no_production_default_behavior_changes():
    agent = SearchAgent()
    assert agent.search_antithetic_rack_pairs is False
    assert agent.opponent_rack_model == "uniform"
    assert agent.candidates == 6
    assert agent.trials == 4
    search_src = (
        Path(__file__).resolve().parents[1] / "scrabble_native" / "src" / "search.rs"
    ).read_text(encoding="utf-8")
    lib_src = (
        Path(__file__).resolve().parents[1] / "scrabble_native" / "src" / "lib.rs"
    ).read_text(encoding="utf-8")
    bridge_src = (
        Path(__file__).resolve().parents[1] / "scrabble_engine" / "native_bridge.py"
    ).read_text(encoding="utf-8")
    agents_src = inspect.getsource(SearchAgent.choose)
    assert "fn sample_opponent_from_pool" in search_src
    assert "antithetic_rack_pairs" in search_src
    assert "diagnostic_legacy_depth2_trial_value_fixed_draw" in search_src
    assert "diagnostic_legacy_depth2_trial_value_fixed_draw" in lib_src
    assert "diagnostic_legacy_depth2_trial_value_fixed_draw" not in bridge_src
    assert "diagnostic_legacy_depth2_trial_value_fixed_draw" not in agents_src
    assert "fn diagnostic_legacy_depth2_trial_values(" in search_src


def _native_key(move):
    return [
        (item.row, item.col, LETTERS.index(item.letter), bool(item.is_blank))
        for item in move.placements
    ]


def _mini_fixed_draw_inputs():
    lexicon = Lexicon(
        ["AT", "TA", "CAT", "RATS", "ART", "RAT", "TAR", "SAT", "AS", "SA"],
        name="magpie-bag-cycle-wrapper-mini",
    )
    game = None
    for seed in range(1, 40):
        candidate = Game.new(lexicon, seed=seed)
        if generate_plays(candidate.board, candidate.racks[0], lexicon):
            game = candidate
            break
    assert game is not None
    plays = generate_plays(game.board, game.racks[0], lexicon)
    assert plays
    _ensure_trie(lexicon)
    native_plays = native_list_plays(game.board, game.racks[0], lexicon)
    assert native_plays
    root = native_plays[0]
    unseen = magpie.unseen_from_view(game.public_view(game.turn))
    pool = magpie.expand_unseen_pool(unseen)
    sampled = [tile.token() for tile in game.racks[1]]
    assert len(sampled) == magpie.RACK_SIZE
    assert magpie.is_submultiset(sampled, pool)
    draw_order = magpie.residual_draw_order(pool, sampled)
    return {
        "board": pack_board_cells(game.board),
        "rack_counts": _rack_counts(game.racks[0]),
        "unseen": unseen,
        "sampled": sampled,
        "draw_order": draw_order,
        "key": _native_key(root),
        "rng_state": random.Random(0).getstate(),
        "pool": pool,
    }


def test_wrapper_equals_direct_serial_kernel_and_reports_complete_finite():
    import scrabble_native

    payload = _mini_fixed_draw_inputs()
    wrapped_value, complete = scrabble_native.diagnostic_legacy_depth2_trial_value_fixed_draw(
        payload["board"],
        payload["rack_counts"],
        payload["unseen"],
        payload["sampled"],
        payload["draw_order"],
        payload["key"],
        payload["rng_state"],
    )
    serial, _parallel = scrabble_native.diagnostic_parallel_depth_parity(
        payload["board"],
        payload["rack_counts"],
        payload["unseen"],
        payload["sampled"],
        payload["draw_order"],
        payload["key"],
        2,
    )
    assert complete is True
    assert math.isfinite(wrapped_value)
    assert math.isfinite(serial)
    assert wrapped_value == pytest.approx(serial)


def test_wrapper_rejects_wrong_rack_size_overdrawn_and_residual_mismatch():
    import scrabble_native

    payload = _mini_fixed_draw_inputs()
    sampled = list(payload["sampled"])
    draw_order = list(payload["draw_order"])

    def call(sampled_rack, residual):
        return scrabble_native.diagnostic_legacy_depth2_trial_value_fixed_draw(
            payload["board"],
            payload["rack_counts"],
            payload["unseen"],
            sampled_rack,
            residual,
            payload["key"],
            payload["rng_state"],
        )

    with pytest.raises(ValueError, match="exactly 7 legal tile tokens"):
        call(sampled[:-1], draw_order + [sampled[-1]])
    with pytest.raises(ValueError, match="physical submultiset"):
        call(["?"] * magpie.RACK_SIZE, draw_order)
    with pytest.raises(ValueError, match="remaining unseen physical multiset"):
        call(sampled, ["Z"] * max(len(draw_order), 1))
    with pytest.raises(ValueError, match="remaining unseen physical multiset"):
        call(sampled, draw_order[:-1] if draw_order else [])
    with pytest.raises(ValueError, match="remaining unseen physical multiset"):
        call(sampled, draw_order + ["Z"])


def _brute_distinct_rack_multisets(pool: list[str]) -> int:
    from itertools import combinations

    seen = {
        tuple(sorted(combo, key=magpie.tile_sort_key))
        for combo in combinations(pool, magpie.RACK_SIZE)
    }
    return len(seen)


def test_distinct_rack_count_matches_brute_force_on_small_pools():
    pools = [
        list("ABCDEFG"),
        list("AAAAAAA"),
        list("AAABBBC"),
        ["A"] * 5 + ["B"] * 4 + ["?"],
        list("ABCDEFGHIJ"),
        ["A"] * 3 + ["B"] * 3 + ["C"] * 3 + ["D"] * 2,
        ["?"] * 2 + list("EEEEEE") + list("AA"),
    ]
    for pool in pools:
        exact = magpie.distinct_rack_multiset_count(pool)
        brute = _brute_distinct_rack_multisets(pool)
        assert exact == brute
        assert exact <= magpie.MAX_DISTINCT_RACKS


def test_distinct_rack_count_large_pool_returns_cap_plus_one_quickly_by_construction():
    pool = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") * 3 + ["?", "?"]
    assert len(pool) >= 80
    source = inspect.getsource(magpie.distinct_rack_multiset_count)
    assert "combinations(" not in source
    t0 = time.perf_counter()
    counted = magpie.distinct_rack_multiset_count(pool)
    elapsed = time.perf_counter() - t0
    assert counted == magpie.MAX_DISTINCT_RACKS + 1
    assert elapsed < 0.05


class _FakeView:
    def __init__(self, unseen: dict[str, int]):
        self.unseen = unseen


class _FakeGame:
    def __init__(
        self,
        *,
        bag_n: int,
        opp_n: int = 7,
        own_n: int = 7,
        over: bool = False,
        turn: int = 0,
        unseen: dict[str, int] | None = None,
    ):
        self.turn = turn
        self.over = over
        self.bag = [object()] * bag_n
        self.racks = [[object()] * own_n, [object()] * opp_n]
        if turn == 1:
            self.racks = [self.racks[1], self.racks[0]]
        self.board = object()
        self._unseen = unseen if unseen is not None else {"A": bag_n + opp_n}

    def public_view(self, _turn):
        return _FakeView(self._unseen)


def test_eligibility_out_of_band_u_skips_legal_move_generation(monkeypatch):
    calls: list[str] = []

    def boom_plays(*_args, **_kwargs):
        calls.append("generate_plays")
        raise AssertionError("legal move generation must not run for out-of-band U")

    def boom_distinct(*_args, **_kwargs):
        calls.append("distinct")
        raise AssertionError("distinct rack count must not run for out-of-band U")

    monkeypatch.setattr("scrabble_engine.moves.generate_plays", boom_plays)
    monkeypatch.setattr(magpie, "distinct_rack_multiset_count", boom_distinct)
    ok, meta = magpie.eligibility_ok(_FakeGame(bag_n=80), lexicon=object())
    assert ok is False
    assert meta["unseen_u"] == 87
    assert meta["legal_root_count"] is None
    assert meta["distinct_racks"] is None
    assert calls == []


def test_eligibility_wrong_opponent_rack_and_empty_bag_skip_generation(monkeypatch):
    calls: list[str] = []

    def boom_plays(*_args, **_kwargs):
        calls.append("generate_plays")
        raise AssertionError("legal move generation must not run")

    monkeypatch.setattr("scrabble_engine.moves.generate_plays", boom_plays)
    monkeypatch.setattr(
        magpie,
        "distinct_rack_multiset_count",
        lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("distinct")),
    )
    wrong_opp, meta_opp = magpie.eligibility_ok(
        _FakeGame(bag_n=4, opp_n=6), lexicon=object()
    )
    empty_bag, meta_bag = magpie.eligibility_ok(
        _FakeGame(bag_n=0), lexicon=object()
    )
    assert wrong_opp is False
    assert empty_bag is False
    assert meta_opp["opponent_rack_size"] == 6
    assert meta_bag["bag_count"] == 0
    assert calls == []


def test_watchdog_expiry_during_fixture_construction_is_incomplete_without_verdict(
    monkeypatch, tmp_path
):
    clock = {"t": 0.0}
    jsonl = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.jsonl"
    md_out = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.md"
    monkeypatch.setattr(magpie, "JSONL_OUT", jsonl)
    monkeypatch.setattr(magpie, "MD_OUT", md_out)
    monkeypatch.setattr(magpie.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(magpie, "seed_exclusion_errors", lambda: [])
    monkeypatch.setattr(magpie, "provenance", lambda: {"git_head": "test", "git_dirty": True})

    class _Lex:
        def __len__(self):
            return magpie.WORD_COUNT

    monkeypatch.setattr(
        "scrabble_engine.lexicon.get_cached_lexicon", lambda *_args, **_kwargs: _Lex()
    )
    monkeypatch.setattr("scrabble_engine.native_bridge._ensure_trie", lambda *_args, **_kwargs: None)

    freeze_calls: list[str] = []
    summarize_calls: list[str] = []

    def fake_build(_lexicon, _seed, watchdog=None):
        magpie.check_watchdog(watchdog, "fixture_construction")
        clock["t"] = magpie.WATCHDOG_S
        magpie.check_watchdog(watchdog, "fixture_construction")
        raise AssertionError("must stop after fixture-construction watchdog expiry")

    def fake_freeze(*_args, **_kwargs):
        freeze_calls.append("freeze")
        raise AssertionError("must not freeze after fixture-construction expiry")

    monkeypatch.setattr(magpie, "build_fixture", fake_build)
    monkeypatch.setattr(magpie, "freeze_candidates", fake_freeze)
    monkeypatch.setattr(
        magpie,
        "summarize",
        lambda *_a, **_k: summarize_calls.append("summarize") or (_ for _ in ()).throw(
            AssertionError("summarize must not run")
        ),
    )
    payload = magpie.execute()
    assert payload["status"] == "INCOMPLETE"
    assert payload["stop_stage"] == "fixture_construction"
    assert freeze_calls == []
    assert summarize_calls == []
    text = md_out.read_text(encoding="utf-8")
    assert "status: INCOMPLETE" in text
    assert "verdict" not in text
    assert "SUPPORT_DIAGNOSTIC" not in text
    assert "NOT_SUPPORTED" not in text
    raw = jsonl.read_text(encoding="utf-8")
    assert "incomplete" in raw
    assert "fixture_frozen" not in raw
    assert "SUPPORT_DIAGNOSTIC" not in raw
    assert "NOT_SUPPORTED" not in raw


@pytest.mark.parametrize("expire_when", ["rank", "return"])
def test_watchdog_expiry_during_candidate_ranking_or_freeze_return_is_incomplete_without_verdict(
    monkeypatch, tmp_path, expire_when
):
    clock = {"t": 0.0}
    jsonl = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.jsonl"
    md_out = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.md"
    monkeypatch.setattr(magpie, "JSONL_OUT", jsonl)
    monkeypatch.setattr(magpie, "MD_OUT", md_out)
    monkeypatch.setattr(magpie.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(magpie, "seed_exclusion_errors", lambda: [])
    monkeypatch.setattr(magpie, "provenance", lambda: {"git_head": "test", "git_dirty": True})

    class _Lex:
        def __len__(self):
            return magpie.WORD_COUNT

    class _DummyMove:
        placements = []

    dummy_moves = [_DummyMove() for _ in range(magpie.CANDIDATE_WIDTH)]

    monkeypatch.setattr(
        "scrabble_engine.lexicon.get_cached_lexicon", lambda *_args, **_kwargs: _Lex()
    )
    monkeypatch.setattr("scrabble_engine.native_bridge._ensure_trie", lambda *_args, **_kwargs: None)
    monkeypatch.setattr("scrabble_engine.moves.generate_plays", lambda *_a, **_k: list(dummy_moves))
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.pack_board_cells", lambda *_a, **_k: b"board"
    )
    monkeypatch.setattr(
        "scrabble_engine.native_bridge._rack_counts", lambda *_a, **_k: [0] * 27
    )

    def fake_rank(*_args, **_kwargs):
        if expire_when == "rank":
            clock["t"] = magpie.WATCHDOG_S
        return list(dummy_moves)

    monkeypatch.setattr("scrabble_engine.agents._rank_search_candidates", fake_rank)
    monkeypatch.setattr(
        magpie,
        "build_fixture",
        lambda *_args, **_kwargs: (_FakeGame(bag_n=2, unseen={"A": 9}), {"ok": True}),
    )

    if expire_when == "return":
        real_freeze = magpie.freeze_candidates

        def wrap_freeze(*args, **kwargs):
            frozen = real_freeze(*args, **kwargs)
            clock["t"] = magpie.WATCHDOG_S
            return frozen

        monkeypatch.setattr(magpie, "freeze_candidates", wrap_freeze)

    summarize_calls: list[str] = []
    monkeypatch.setattr(
        magpie,
        "summarize",
        lambda *_a, **_k: summarize_calls.append("summarize")
        or (_ for _ in ()).throw(AssertionError("summarize must not run")),
    )
    payload = magpie.execute()
    assert payload["status"] == "INCOMPLETE"
    assert payload["stop_stage"] == "fixture_freeze"
    assert summarize_calls == []
    text = md_out.read_text(encoding="utf-8")
    assert "status: INCOMPLETE" in text
    assert "verdict" not in text
    assert "SUPPORT_DIAGNOSTIC" not in text
    assert "NOT_SUPPORTED" not in text
    raw = jsonl.read_text(encoding="utf-8") if jsonl.is_file() else ""
    assert "incomplete" in raw
    assert "fixture_frozen" not in raw
    assert "SUPPORT_DIAGNOSTIC" not in raw
    assert "NOT_SUPPORTED" not in raw


def test_eligibility_watchdog_checked_around_legal_move_generation(monkeypatch):
    clock = {"t": 0.0}
    plays_calls = {"n": 0}

    def fake_plays(*_args, **_kwargs):
        plays_calls["n"] += 1
        clock["t"] = magpie.WATCHDOG_S
        return [object()] * magpie.MIN_LEGAL_ROOTS

    monkeypatch.setattr("scrabble_engine.moves.generate_plays", fake_plays)
    monkeypatch.setattr(
        magpie,
        "distinct_rack_multiset_count",
        lambda *_a, **_k: (_ for _ in ()).throw(
            AssertionError("distinct must not run after watchdog expiry")
        ),
    )
    monkeypatch.setattr(magpie.time, "monotonic", lambda: clock["t"])
    game = _FakeGame(bag_n=2, unseen={"A": 9})
    with pytest.raises(magpie.IncompleteCycle) as exc:
        magpie.eligibility_ok(game, lexicon=object(), watchdog={"start": 0.0})
    assert exc.value.stage == "fixture_construction"
    assert plays_calls["n"] == 1


def test_evaluate_candidate_watchdog_after_native_never_returns_value(monkeypatch):
    clock = {"t": 0.0}

    def fake_native(*_args, **_kwargs):
        clock["t"] = magpie.WATCHDOG_S
        return 1.0, True

    import scrabble_native

    monkeypatch.setattr(magpie.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(
        scrabble_native, "diagnostic_legacy_depth2_trial_value_fixed_draw", fake_native
    )
    frozen = {"pool": list("ABCDEFG"), "board": b"", "rack_counts": [], "unseen": []}
    with pytest.raises(magpie.IncompleteCycle) as exc:
        magpie.evaluate_candidate(frozen, [], list("ABCDEFG"), None, {"start": 0.0})
    assert exc.value.stage == "native_evaluation"


def _stub_execute_cycle(monkeypatch, tmp_path, clock, run_arm):
    jsonl = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.jsonl"
    md_out = tmp_path / "2026-12-11-magpie-bag-cycle-equal-work-profile.md"
    monkeypatch.setattr(magpie, "JSONL_OUT", jsonl)
    monkeypatch.setattr(magpie, "MD_OUT", md_out)
    monkeypatch.setattr(magpie.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(magpie, "seed_exclusion_errors", lambda: [])
    monkeypatch.setattr(magpie, "provenance", lambda: {"git_head": "test", "git_dirty": True})

    class _Lex:
        def __len__(self):
            return magpie.WORD_COUNT

    monkeypatch.setattr(
        "scrabble_engine.lexicon.get_cached_lexicon", lambda *_args, **_kwargs: _Lex()
    )
    monkeypatch.setattr("scrabble_engine.native_bridge._ensure_trie", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(magpie, "build_fixture", lambda *_args, **_kwargs: (object(), {"ok": True}))
    monkeypatch.setattr(
        magpie,
        "freeze_candidates",
        lambda *_args, **_kwargs: {
            "board": b"",
            "rack_counts": [0] * 27,
            "unseen": [("A", 8)],
            "candidate_keys": [[] for _ in range(magpie.CANDIDATE_WIDTH)],
            "pool": ["A"] * 8,
            "u": 8,
            "digest": "stub-digest",
            "lexicon": None,
        },
    )

    def fake_oracle(_frozen, _rng, watchdog):
        magpie.check_watchdog(watchdog, "oracle")
        return [float(i) for i in range(magpie.CANDIDATE_WIDTH)]

    monkeypatch.setattr(magpie, "oracle_means", fake_oracle)
    monkeypatch.setattr(magpie, "run_arm_block", run_arm)
    summarize_calls = []

    def boom_summarize(*_args, **_kwargs):
        summarize_calls.append("summarize")
        raise AssertionError("summarize must not run after watchdog expiry")

    monkeypatch.setattr(magpie, "summarize", boom_summarize)
    return jsonl, md_out, summarize_calls


def _stub_arm_result(arm, timed):
    clocks = magpie.empty_clocks()
    if timed:
        clocks = {
            "wall_seconds": 1.0,
            "process_time_seconds": 1.0,
            "psutil_user_seconds": 0.5,
            "psutil_system_seconds": 0.5,
            "psutil_user_system_sum_seconds": 1.0,
        }
    return {
        "arm": arm,
        "hat_mu": [0.0] * magpie.CANDIDATE_WIDTH,
        "completed_evaluations_total": magpie.EVALS_PER_BLOCK,
        "completed_rack_evaluations_per_candidate": magpie.EVALS_PER_CANDIDATE,
        "coverage": 1.0,
        "timed": timed,
        **clocks,
    }


def test_watchdog_expiry_on_last_evaluation_is_incomplete_without_verdict(monkeypatch, tmp_path):
    clock = {"t": 0.0}
    arm_calls = {"n": 0}
    last = magpie.N_POSITIONS * magpie.N_REP * 2

    def fake_arm(frozen, arm, fixture_seed, replicate, timed, rng_state, watchdog):
        magpie.check_watchdog(watchdog, f"arm_{arm}_{replicate}")
        result = _stub_arm_result(arm, timed)
        arm_calls["n"] += 1
        if arm_calls["n"] == last:
            clock["t"] = magpie.WATCHDOG_S
        magpie.check_watchdog(watchdog, "native_evaluation")
        return result

    jsonl, md_out, summarize_calls = _stub_execute_cycle(monkeypatch, tmp_path, clock, fake_arm)
    payload = magpie.execute()
    assert payload["status"] == "INCOMPLETE"
    assert payload["stop_stage"] == "native_evaluation"
    assert summarize_calls == []
    text = md_out.read_text(encoding="utf-8")
    assert "status: INCOMPLETE" in text
    assert "verdict" not in text
    assert "primary_mse" not in text
    assert "SUPPORT_DIAGNOSTIC" not in text
    assert "NOT_SUPPORTED" not in text
    assert jsonl.is_file()
    raw = jsonl.read_text(encoding="utf-8")
    assert "incomplete" in raw
    assert "SUPPORT_DIAGNOSTIC" not in raw
    assert "NOT_SUPPORTED" not in raw


def test_watchdog_expiry_before_success_summary_is_incomplete(monkeypatch, tmp_path):
    clock = {"t": 0.0}

    def fake_arm(frozen, arm, fixture_seed, replicate, timed, rng_state, watchdog):
        magpie.check_watchdog(watchdog, f"arm_{arm}_{replicate}")
        return _stub_arm_result(arm, timed)

    jsonl, md_out, summarize_calls = _stub_execute_cycle(monkeypatch, tmp_path, clock, fake_arm)

    real_append = magpie.append_jsonl

    def wrap_append(path, row):
        real_append(path, row)
        if row.get("stage") == "position_summary" and row.get("position_index") == magpie.N_POSITIONS - 1:
            clock["t"] = magpie.WATCHDOG_S

    monkeypatch.setattr(magpie, "append_jsonl", wrap_append)
    payload = magpie.execute()
    assert payload["status"] == "INCOMPLETE"
    assert payload["stop_stage"] == "summary"
    assert summarize_calls == []
    text = md_out.read_text(encoding="utf-8")
    assert "status: INCOMPLETE" in text
    assert "primary_mse_geomean" not in text
    assert "verdict" not in text
    assert jsonl.is_file()
    assert "incomplete" in jsonl.read_text(encoding="utf-8")
