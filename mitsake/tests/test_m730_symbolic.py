import pytest

from scrabble_engine.m730_symbolic import (
    action_feature_rows,
    canonical,
    choose,
    descriptor,
    evaluate,
    evolve,
    node_count,
    program_id,
    regret,
    tree_depth,
    valid,
)


def test_safe_grammar_protected_division_and_clamping():
    features = {"move_score": 3.0, "equity": 2.0}
    assert evaluate(["div", "move_score", 0.0], features) == 3.0
    assert evaluate(["mul", "move_score", 1e9], features) == 1e6
    assert valid(["add", "equity", 1.0])
    assert not valid(["exec", "equity"])
    assert not valid(["add", "equity"])


def test_expression_complexity_and_deterministic_program_identity():
    program = ["sub", "move_score", ["abs", "equity"]]
    assert node_count(program) == 4
    assert tree_depth(program) == 3
    assert canonical(program) == canonical(program)
    assert program_id(program) == program_id(program)


def test_action_choice_uses_frozen_support_order_for_ties():
    actions = [{"equity": 0.2}, {"equity": 0.5}, {"equity": 0.5}]
    assert choose("equity", actions) == 1


def test_phase_descriptor_and_equal_root_regret():
    roots = [
        {"bag_count": 50, "actions": [
            {"features": {"equity": 0.9, "move_score": 0.0}, "value": 5.0},
            {"features": {"equity": 0.8, "move_score": 1.0}, "value": 4.0},
        ]},
        {"bag_count": 10, "actions": [
            {"features": {"equity": 0.7, "move_score": 0.0}, "value": 3.0},
            {"features": {"equity": 0.8, "move_score": 1.0}, "value": 3.0},
        ]},
    ]
    assert regret("move_score", roots) == pytest.approx(0.5)
    assert descriptor("move_score", roots) == (1, 2)


def test_feature_rows_are_finite_and_match_frozen_terminal_set():
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m730_symbolic import TERMINALS

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=7300001)
    play_match(game, lambda player: GreedyAgent(), max_turns=1)
    view = game.public_view(0)
    from scrabble_engine.moves import generate_plays

    actions = generate_plays(view.board, view.rack, view.lexicon)[:12]
    assert len(actions) >= 1
    rows = action_feature_rows(view, actions)
    assert len(rows) == len(actions)
    assert all(set(row) == set(value for value in TERMINALS if isinstance(value, str)) for row in rows)
    assert all(all(__import__("math").isfinite(value) for value in row.values()) for row in rows)


def test_small_evolution_is_repeatable_and_keeps_qd_lineage(monkeypatch):
    import scrabble_engine.m730_symbolic as m730

    monkeypatch.setattr(m730, "PROGRAM_BUDGET", 80)
    monkeypatch.setattr(m730, "INIT_PROGRAMS", 16)
    feature_names = [value for value in m730.TERMINALS if isinstance(value, str)]
    roots = [{
        "bag_count": 40 if root_index == 0 else 10,
        "actions": [{
            "features": {**{name: 0.0 for name in feature_names},
                         "equity": index / 12, "move_score": (11 - index) / 12},
            "value": float(11 - index),
        } for index in range(12)],
    } for root_index in range(2)]
    first = evolve(roots, method="qd", seed=73)
    second = evolve(roots, method="qd", seed=73)
    assert first.evaluated == 80
    assert first.winner["id"] == second.winner["id"]
    assert first.archive
    assert all(item["descriptor"] and item["id"] for item in first.archive)
