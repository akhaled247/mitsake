"""M863: finite witness for independent evaluation of frozen policies."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import random

MEANS = ((0.60, 0.55, 0.50), (0.58, 0.57, 0.56))
SAMPLES_PER_ROOT = 120


@dataclass(frozen=True)
class ArmResult:
    root: int
    policy: int
    estimate: float
    exact_value: float
    selection_indices: tuple[int, ...]
    evaluation_indices: tuple[int, ...]


@dataclass(frozen=True)
class StreamResult:
    seed: int
    control: tuple[ArmResult, ...]
    treatment: tuple[ArmResult, ...]
    control_root: int
    treatment_root: int
    control_error: float
    treatment_error: float
    control_regret: float
    treatment_regret: float

    def jsonable(self):
        return asdict(self)


def exact_values(means=MEANS):
    """Independent tabular oracle: best fixed continuation value per root."""
    if len(means) != 2 or any(len(row) != 3 for row in means):
        raise ValueError("M863 oracle expects a 2x3 exact mean table")
    if any(not (0.0 <= value <= 1.0) for row in means for value in row):
        raise ValueError("means must be finite utility values in [0,1]")
    return tuple(max(row) for row in means)


def _mean(xs):
    if not xs:
        raise ValueError("cannot average an empty sample")
    return sum(xs) / len(xs)


def run_stream(seed: int, means=MEANS, sigma: float = 0.50) -> StreamResult:
    """Compare equal-work same-sample and train/freeze/evaluate estimators."""
    if sigma < 0:
        raise ValueError("sigma must be nonnegative")
    oracle = exact_values(means)
    rng = random.Random(seed)
    # Potential outcomes are generated once so both procedures share streams.
    # Treatment training uses [0,20); held-out evaluation uses [20,80).
    samples = tuple(
        tuple(tuple(means[r][p] + rng.gauss(0.0, sigma) for _ in range(80))
              for p in range(3))
        for r in range(2)
    )

    control, treatment = [], []
    for root in range(2):
        control_means = tuple(_mean(samples[root][p][:40]) for p in range(3))
        cp = max(range(3), key=lambda p: (control_means[p], -p))
        control.append(ArmResult(root, cp, control_means[cp], means[root][cp],
                                 tuple(range(40)), tuple(range(40))))

        train_means = tuple(_mean(samples[root][p][:20]) for p in range(3))
        tp = max(range(3), key=lambda p: (train_means[p], -p))
        eval_indices = tuple(range(20, 80))
        estimate = _mean(tuple(samples[root][tp][i] for i in eval_indices))
        treatment.append(ArmResult(root, tp, estimate, means[root][tp],
                                   tuple(range(20)), eval_indices))

    control_root = max(range(2), key=lambda r: (control[r].estimate, -r))
    treatment_root = max(range(2), key=lambda r: (treatment[r].estimate, -r))
    control_error = sum(abs(x.estimate - x.exact_value) for x in control) / 2
    treatment_error = sum(abs(x.estimate - x.exact_value) for x in treatment) / 2
    return StreamResult(
        seed, tuple(control), tuple(treatment), control_root, treatment_root,
        control_error, treatment_error,
        oracle[0] - control[control_root].exact_value,
        oracle[0] - treatment[treatment_root].exact_value,
    )


def paired_bootstrap_lower(differences, seed=86308600, draws=20_000, alpha=0.05):
    """Percentile one-sided lower bound over independent paired streams."""
    if not differences or draws <= 0 or not 0 < alpha < 1:
        raise ValueError("invalid bootstrap inputs")
    rng = random.Random(seed)
    n = len(differences)
    means = sorted(_mean([differences[rng.randrange(n)] for _ in range(n)])
                   for _ in range(draws))
    return means[int(alpha * draws)]


def work_counts(result: StreamResult):
    return {
        "control_per_root": sum(len(x.evaluation_indices) for x in result.control),
        "treatment_per_root": [
            len(x.selection_indices) * 3 + len(x.evaluation_indices)
            for x in result.treatment
        ],
    }
