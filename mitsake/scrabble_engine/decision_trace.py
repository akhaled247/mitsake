"""Opt-in research traces for one SearchAgent decision.

These records are not part of public game state. They may include sampled
unseen multisets drawn by the search. They do not include the opponent's
actual rack. Disabled search does not construct them.
"""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field


def champion_selected_index(means: list[float]) -> int:
    """Same tie-break as the depth-1 champion loop: strict ``>``, earlier candidate wins."""
    best_index = 0
    best_value = -10**18
    for index, mean in enumerate(means):
        if mean > best_value:
            best_value = mean
            best_index = index
    return best_index


def ranks_from_means(means: list[float]) -> list[int]:
    """1-based ranks. Ties keep the earlier equity-order index ahead."""
    order = sorted(range(len(means)), key=lambda index: (-means[index], index))
    ranks = [0] * len(means)
    for rank, index in enumerate(order, start=1):
        ranks[index] = rank
    return ranks


def sample_identifier(letters: list[str]) -> str:
    canonical = "".join(sorted(letters))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def canonical_multiset(letters: list[str]) -> str:
    return "".join(sorted(letters))


def bag_phase(bag_count: int) -> str:
    """Locked EX-026 bins. Early is a full bag through 60 tiles still unseen in the bag."""
    if bag_count >= 60:
        return "early"
    if bag_count >= 20:
        return "mid"
    return "late"


@dataclass(slots=True)
class TrialRecord:
    trial_index: int
    sample_id: str
    sampled_unseen_multiset: str
    reply_score: float | None
    utility: float
    utility_kind: str


@dataclass(slots=True)
class CandidateRecord:
    candidate_index: int
    stable_id: int
    notation: str
    equity_rank: int
    equity: float
    score: int
    leave: float
    exposure: float
    trials: list[TrialRecord]
    mean_utility: float
    mean_reply: float | None
    final_rank: int


@dataclass(slots=True)
class DecisionTrace:
    """Research artifact. Not a public view and not a production policy."""

    research_artifact: bool
    label: str
    formula: str
    trial_count: int
    selected_index: int
    selected_notation: str
    equity_best_notation: str
    equity_best_selected: bool
    candidates: list[CandidateRecord]
    component_delta: dict[str, float | None] | None = None
    bag_count: int | None = None
    ply: int | None = None
    extras: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["research_artifact"] = True
        return payload


def component_delta(chosen: CandidateRecord, equity_best: CandidateRecord) -> dict[str, float | None]:
    """Chosen minus equity-best. A negative immediate score is a score sacrifice."""
    reply_delta = None
    if chosen.mean_reply is not None and equity_best.mean_reply is not None:
        reply_delta = chosen.mean_reply - equity_best.mean_reply
    return {
        "immediate_score": float(chosen.score - equity_best.score),
        "leave": chosen.leave - equity_best.leave,
        "exposure": chosen.exposure - equity_best.exposure,
        "mean_reply": reply_delta,
        "mean_utility": chosen.mean_utility - equity_best.mean_utility,
    }


def _mean_reply(candidate: CandidateRecord) -> float:
    replies = [trial.reply_score for trial in candidate.trials if trial.reply_score is not None]
    if len(replies) != len(candidate.trials) or not replies:
        raise ValueError("ablation needs a legacy reply on every trial")
    return sum(replies) / len(replies)


def ablation_means(candidates: list[CandidateRecord], mode: str) -> list[float]:
    """Diagnostic re-ranking only. Not a candidate policy.

    ``hold_*`` pins that component to the equity-best candidate (index 0).
    ``drop_*`` removes it. Holding a component at one common value ranks the
    same moves as dropping it.
    """
    if not candidates:
        return []
    anchor = candidates[0]
    means: list[float] = []
    for candidate in candidates:
        score = float(candidate.score)
        leave = candidate.leave
        reply = _mean_reply(candidate)
        if mode in ("actual", "champion"):
            value = score - reply + leave
        elif mode in ("drop_reply", "hold_reply"):
            value = score + leave
        elif mode in ("drop_score", "hold_score"):
            value = -reply + leave
        elif mode in ("drop_leave", "hold_leave"):
            value = score - reply
        elif mode == "drop_exposure":
            # Exposure is not in the champion trial utility. Dropping it changes nothing.
            value = score - reply + leave
        else:
            raise ValueError(mode)
        if mode == "hold_reply":
            value = score - _mean_reply(anchor) + leave
        elif mode == "hold_score":
            value = float(anchor.score) - reply + leave
        elif mode == "hold_leave":
            value = score - reply + anchor.leave
        means.append(value)
    return means


def ablation_selected(candidates: list[CandidateRecord], mode: str) -> int:
    return champion_selected_index(ablation_means(candidates, mode))
