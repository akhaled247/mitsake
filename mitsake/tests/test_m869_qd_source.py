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

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from scrabble_engine.m869_qd_source import (
    INITIAL_GENOMES,
    MAX_DESCRIPTOR_CELLS,
    active_weights,
    archive_elites,
    choose_public_action,
    common_cells_by_parity,
    coverage_gate,
    descriptor_universe,
    make_children,
    validate_genome,
)
from scrabble_engine.moves import generate_exchanges, generate_plays, pass_move

spec = importlib.util.spec_from_file_location(
    "m869_qd_policy_source", SCRIPTS / "m869_qd_policy_source.py"
)
assert spec is not None and spec.loader is not None
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def test_descriptor_universe_has_nine_cells_and_no_invariant_occupancy_axis():
    universe = descriptor_universe()
    assert len(universe) == MAX_DESCRIPTOR_CELLS == 9
    assert {cell[0] for cell in universe} == {0, 1}
    assert {cell[1] for cell in universe if cell[0] == 0} == {0}
    assert {cell[1] for cell in universe if cell[0] == 1} == {0, 1}


def test_initial_genomes_are_valid_and_phase_switch_uses_public_bag_count():
    lexicon = Lexicon(["AT", "TA"])
    view = Game.new(lexicon, seed=1).public_view()
    for genome in INITIAL_GENOMES:
        assert validate_genome(genome) == genome
    genome = (2, 6, 2, 1, 0, 2, 0, 4, -4)
    view.bag_count = 22
    assert active_weights(view, genome) == (6, 2, 1, 0)
    view.bag_count = 21
    assert active_weights(view, genome) == (2, 0, 4, -4)


def test_genome_validation_rejects_bad_switch_and_weight():
    with pytest.raises(ValueError):
        validate_genome((5, 0, 0, 0, 0, 0, 0, 0, 0))
    with pytest.raises(ValueError):
        validate_genome((0, 9, 0, 0, 0, 0, 0, 0, 0))
    with pytest.raises(ValueError):
        validate_genome((0, 0, 0, 0))


def test_archive_quality_uses_distinct_seed_hits_and_stable_genome_tie():
    a = INITIAL_GENOMES[0]
    b = INITIAL_GENOMES[1]
    cell = (0, 0, 0)
    archive = archive_elites([
        (cell, b, 1, "p01"), (cell, b, 1, "p01"),
        (cell, a, 2, "p00"), (cell, a, 4, "p00"),
    ])
    assert archive[cell].genome == a
    assert archive[cell].seed_hits == 2
    assert archive[cell].source_policy_ids == ("p00",)
    tied = archive_elites([(cell, b, 1, "p01"), (cell, a, 2, "p00")])
    assert tied[cell].genome == min(a, b)
    with pytest.raises(ValueError):
        archive_elites([((1, 1, 3), a, 1)])


def test_children_are_deterministic_valid_and_mutate_archived_parents():
    archive = archive_elites([
        ((0, 0, 0), INITIAL_GENOMES[0], 1, "p00"),
        ((1, 1, 2), INITIAL_GENOMES[5], 2, "p05"),
    ])
    children = make_children(archive)
    assert len(children) == 8
    assert children == make_children(archive)
    for child in children:
        validate_genome(child)
    assert any(child not in {INITIAL_GENOMES[0], INITIAL_GENOMES[5]} for child in children)
    assert make_children({}) == ()


def test_coverage_gate_is_attainable_and_enforces_the_proven_bound():
    assert coverage_gate(3, 2)
    assert not coverage_gate(2, 1)
    assert not coverage_gate(3, 3)
    with pytest.raises(ValueError):
        coverage_gate(10, 0)
    rows = [(2, (0, 0, 0)), (3, (0, 0, 0)), (4, (1, 1, 2)), (5, None)]
    assert common_cells_by_parity(rows) == frozenset({(0, 0, 0)})


def test_public_policy_returns_a_legal_action():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=8690999)
    view = game.public_view()
    action = choose_public_action(view, INITIAL_GENOMES[0])
    plays = generate_plays(view.board, view.rack, view.lexicon)
    exchanges = generate_exchanges(view.rack, view.bag_count)
    if plays:
        assert action in plays
    elif exchanges:
        assert action in exchanges
    else:
        assert action == pass_move()
    game.apply(action)
    game.assert_tile_invariant()


def test_same_seed_policy_replay_has_identical_public_action_digest():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    genome = INITIAL_GENOMES[6]
    deadline = time.monotonic() + 120.0
    left = runner._play_policy(1, lexicon, genome, "replay", "test", deadline)
    right = runner._play_policy(1, lexicon, genome, "replay", "test", deadline)
    assert left["complete"] and right["complete"]
    assert left["action_digest"] == right["action_digest"]
    assert left["descriptor"] == right["descriptor"]
