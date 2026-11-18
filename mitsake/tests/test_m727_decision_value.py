from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m727_decision_value import select_root_actions, score_root_labels


def test_selection_is_label_blind_and_all_validation_calls_are_paired(monkeypatch):
    import scrabble_engine.m727_decision_value as model

    game = Game.new(get_cached_lexicon(default_lexicon_path()), seed=7270601)
    first_view = game.public_view()
    previous_move = GreedyAgent().choose(first_view)
    game.apply(previous_move)
    root_view = game.public_view()
    previous_view = root_view
    racks = (("A", "B", "C", "D", "E", "F", "G"),)
    calls = []

    def fake_value(view, move, rack, seed):
        calls.append((move.placement_key(), tuple(rack), seed))
        return float(move.score)

    monkeypatch.setattr(model, "_value", fake_value)
    selected = select_root_actions(
        root_view,
        previous_view,
        previous_move,
        posterior_particles=((racks[0], 1.0),),
        physical_prior_particles=((racks[0], 1.0),),
        seed=7270602,
        candidate_count=2,
    )
    assert selected.discovery_calls == 2 * 2 * 64
    assert len(calls) == selected.discovery_calls

    result = score_root_labels(
        root_view,
        selected,
        tuple(root_view.unseen.elements())[: root_view.opponent_rack_size],
        seed=7270603,
    )
    assert result["discovery_calls"] == 3 * 2 * 64
    assert result["validation_calls"] == 3 * 256
    assert len(result["validation_trial_values"]["posterior"]) == 256
    assert result["posterior_minus_uniform"] == 0.0
