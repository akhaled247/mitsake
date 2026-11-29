from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import time

import pytest

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
SCRIPTS = ROOT / "mitsake" / "scripts"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(SCRIPTS))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from scrabble_engine.m869_qd_source import MAX_DESCRIPTOR_CELLS, descriptor_universe
from scrabble_engine.m871_qd_source import (
    GREEDY_PROGRAM,
    OFFSPRING_PROGRAMS,
    SWITCH_BAGS,
    archive_elites,
    choose_action,
    common_cells_by_parity,
    coverage_gate,
    validate_program,
)
from scrabble_engine.moves import generate_exchanges, generate_plays, pass_move

spec = importlib.util.spec_from_file_location(
    "m871_greedy_seeded_qd_source", SCRIPTS / "m871_greedy_seeded_qd_source.py"
)
assert spec is not None and spec.loader is not None
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def test_program_set_is_exactly_eight_registered_structural_mutations():
    assert len(OFFSPRING_PROGRAMS) == 8
    assert {program.switch_bag for program in OFFSPRING_PROGRAMS} == set(SWITCH_BAGS)
    assert len({program.late_weights for program in OFFSPRING_PROGRAMS}) == 2
    assert len({program.program_id for program in OFFSPRING_PROGRAMS}) == 8
    for program in OFFSPRING_PROGRAMS:
        assert validate_program(program) == program


def test_exact_greedy_program_matches_greedy_agent_on_public_views():
    lexicon = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "RATE", "TARE"])
    for seed in range(12):
        game = Game.new(lexicon, seed=seed)
        view = game.public_view()
        assert choose_action(view, GREEDY_PROGRAM) == GreedyAgent().choose(view)


def test_phase_mutation_uses_exact_greedy_above_switch_and_legal_actions_below():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=2718)
    view = game.public_view()
    program = next(p for p in OFFSPRING_PROGRAMS if p.switch_bag == 14)
    view.bag_count = 15
    assert choose_action(view, program) == GreedyAgent().choose(view)
    view.bag_count = 14
    action = choose_action(view, program)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    exchanges = generate_exchanges(view.rack, view.bag_count)
    if plays:
        assert action in plays
    elif exchanges:
        assert action in exchanges
    else:
        assert action == pass_move()


def test_archive_uses_jeffreys_hit_rate_and_greedy_tie_preference():
    program = OFFSPRING_PROGRAMS[0]
    cell = (0, 0, 0)
    archive = archive_elites(
        [(cell, GREEDY_PROGRAM, 1), (cell, program, 2)],
        {"G": 64, program.program_id: 4},
    )
    assert archive[cell].program == program
    assert archive[cell].hits == 1
    assert archive[cell].evaluations == 4
    assert archive[cell].posterior_mean == pytest.approx(0.3)

    tied = archive_elites(
        [(cell, GREEDY_PROGRAM, 1), (cell, program, 2)],
        {"G": 4, program.program_id: 4},
    )
    assert tied[cell].program == GREEDY_PROGRAM


def test_archive_rejects_unregistered_descriptors_or_missing_exposure_counts():
    cell = (0, 0, 0)
    with pytest.raises(ValueError):
        archive_elites([((1, 1, 3), GREEDY_PROGRAM, 1)], {"G": 4})
    with pytest.raises(ValueError):
        archive_elites([(cell, GREEDY_PROGRAM, 1)], {})
    assert len(descriptor_universe()) == MAX_DESCRIPTOR_CELLS == 9


def test_parity_common_metric_and_advance_gate():
    rows = [(1, (0, 0, 0)), (2, (0, 0, 0)), (3, (1, 1, 2)), (4, (1, 1, 2))]
    common = common_cells_by_parity(rows)
    assert common == frozenset({(0, 0, 0), (1, 1, 2)})
    assert coverage_gate(3, 2)
    assert not coverage_gate(2, 1)
    assert not coverage_gate(3, 3)


def test_same_seed_complete_policy_replay_matches_action_digest():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    program = next(p for p in OFFSPRING_PROGRAMS if p.switch_bag == 21)
    deadline = time.monotonic() + 120.0
    left = runner._play_program(2, lexicon, program, "test", deadline)
    right = runner._play_program(2, lexicon, program, "test", deadline)
    assert left["complete"] and right["complete"]
    assert left["action_digest"] == right["action_digest"]
    assert left["descriptor"] == right["descriptor"]

