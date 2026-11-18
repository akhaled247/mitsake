"""Research-only common-world depth-2 utility adapter for M673."""
from __future__ import annotations

from collections.abc import Sequence

from .game import PublicView
from .moves import Move
from .native_bridge import native_diagnostic_depth2_trial_value

M673_REPLY_MODELS = ("max_score", "score_top3_uniform", "equity_softmax_all")


def evaluate_reply_model_world(
    view: PublicView,
    move: Move,
    sampled_opponent_rack: Sequence,
    *,
    reply_model: str,
    rng_seed: int,
) -> float:
    """Evaluate one frozen root action/rack world using native depth-2 semantics."""
    if reply_model not in M673_REPLY_MODELS:
        raise ValueError(f"unsupported M673 reply model: {reply_model}")
    return native_diagnostic_depth2_trial_value(
        view,
        move,
        sampled_opponent_rack,
        seed=rng_seed,
        transition="legacy",
        reply_model=reply_model,
    )
