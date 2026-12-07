"""M-387 transition forwarding at the fixed-world native diagnostic seam."""

import sys
from types import SimpleNamespace

import pytest

from scrabble_engine import native_bridge


@pytest.mark.parametrize("transition", ["legacy", "legal_state"])
def test_diagnostic_depth2_bridge_forwards_transition(monkeypatch, transition):
    captured = {}

    def diagnostic(*args):
        captured["args"] = args
        return 7.5

    monkeypatch.setitem(sys.modules, "scrabble_native", SimpleNamespace(
        diagnostic_depth2_trial_value=diagnostic,
    ))
    monkeypatch.setattr(native_bridge, "_ensure_trie", lambda _lexicon: None)
    monkeypatch.setattr(native_bridge, "pack_board_cells", lambda _board: [0] * 225)
    monkeypatch.setattr(native_bridge, "_rack_counts", lambda _rack: [0] * 27)

    placement = SimpleNamespace(row=7, col=7, letter="A", is_blank=False)
    view = SimpleNamespace(
        lexicon=object(), board=object(), rack=object(), unseen={"A": 2},
        consecutive_zeros=0, endgame_mode="wespa_double",
    )
    move = SimpleNamespace(placements=[placement])
    value = native_bridge.native_diagnostic_depth2_trial_value(
        view, move, ["B"], seed=3, transition=transition,
    )

    assert value == 7.5
    assert captured["args"][6] == transition


def test_diagnostic_depth2_bridge_defaults_to_legal_state(monkeypatch):
    captured = {}

    def diagnostic(*args):
        captured["args"] = args
        return 0.0

    monkeypatch.setitem(sys.modules, "scrabble_native", SimpleNamespace(
        diagnostic_depth2_trial_value=diagnostic,
    ))
    monkeypatch.setattr(native_bridge, "_ensure_trie", lambda _lexicon: None)
    monkeypatch.setattr(native_bridge, "pack_board_cells", lambda _board: [0] * 225)
    monkeypatch.setattr(native_bridge, "_rack_counts", lambda _rack: [0] * 27)
    placement = SimpleNamespace(row=7, col=7, letter="A", is_blank=False)
    view = SimpleNamespace(
        lexicon=object(), board=object(), rack=object(), unseen={"A": 2},
        consecutive_zeros=0, endgame_mode="wespa_double",
    )
    move = SimpleNamespace(placements=[placement])

    native_bridge.native_diagnostic_depth2_trial_value(view, move, ["B"], seed=3)

    assert captured["args"][6] == "legal_state"


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("max_score", (0, 10.0, False)),
        ("score_top3_uniform", (3, 10.0, True)),
        ("equity_softmax_all", (2 * sys.maxsize + 1, 4.0, False)),
    ],
)
def test_diagnostic_bridge_maps_frozen_m673_native_reply_modes(monkeypatch, model, expected):
    captured = {}

    def diagnostic(*args):
        captured["args"] = args
        return 2.0

    monkeypatch.setitem(sys.modules, "scrabble_native", SimpleNamespace(
        diagnostic_depth2_trial_value=diagnostic,
    ))
    monkeypatch.setattr(native_bridge, "_ensure_trie", lambda _lexicon: None)
    monkeypatch.setattr(native_bridge, "pack_board_cells", lambda _board: [0] * 225)
    monkeypatch.setattr(native_bridge, "_rack_counts", lambda _rack: [0] * 27)
    placement = SimpleNamespace(row=7, col=7, letter="A", is_blank=False)
    view = SimpleNamespace(
        lexicon=object(), board=object(), rack=object(), unseen={"A": 2},
        consecutive_zeros=0, endgame_mode="wespa_double",
    )
    move = SimpleNamespace(placements=[placement])

    assert native_bridge.native_diagnostic_depth2_trial_value(
        view, move, ["B"], seed=3, transition="legacy", reply_model=model,
    ) == 2.0
    assert captured["args"][9:] == expected


def test_m673_reply_models_reject_the_legal_state_transition():
    view = SimpleNamespace(lexicon=None)
    move = SimpleNamespace(placements=[])
    with pytest.raises(ValueError, match="supported only for legacy"):
        native_bridge.native_diagnostic_depth2_trial_value(
            view, move, [], seed=3, transition="legal_state", reply_model="score_top3_uniform",
        )


def test_diagnostic_depth2_bridge_rejects_unknown_transition():
    view = SimpleNamespace(lexicon=None)
    move = SimpleNamespace(placements=[])
    with pytest.raises(ValueError, match="transition must be"):
        native_bridge.native_diagnostic_depth2_trial_value(
            view, move, [], seed=0, transition="invented",
        )
