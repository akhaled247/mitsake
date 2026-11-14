# M-431 preregistration: preserve completed exact root work at timeout

## Hypothesis and mechanism

When a deadline-bounded exact endgame search times out inside a later root action, Mitsake currently discards any already completed root-action evaluations and falls back to the legal move with the highest immediate score. Returning the best fully completed root action instead should reduce exact continuation regret on those decisions at identical compute. If no root action has completed, the existing immediate-score fallback remains the safe choice. Alpha-beta bounds are used only to rank root actions in the current pass; only actions whose child search returned before the deadline can become the incumbent.

This is a narrow anytime-search mechanism, distinct from increasing depth, changing move ordering, PEG/pre-endgame enumeration, or tuning constants. Macondo's documented PEG solves enumerate hidden bag draw permutations (up to six tiles in its documented implementation) and can be expensive; M-431 does not copy that design or widen into nonempty-bag states.

## Preregistered evaluation

- **Baseline:** current bounded exact solver, which returns the immediate-score-max legal move on every incomplete solve.
- **Treatment:** same root ordering, alpha-beta, transposition table, and time budget; retain a best root action only after its full child search completes, and return it on timeout. Otherwise use the baseline fallback.
- **Frozen cohort:** the three M-420/M-423 train/validation positions `(20267171,10)`, `(20267202,13)`, `(20267238,12)`, each repeated three times at the existing 5,750 ms exact / 6,000 ms decision budgets. No M-417 test traces or new seeds.
- **Primary metric:** paired change in exact continuation regret, with each returned move applied and the remaining bag-empty position solved exactly from the actual side to move; regret is exact root utility minus returned-move continuation utility. Report each position separately and the nine-decision mean/median. Do not use the historical perspective-mismatched values.
- **Secondary metrics:** legal return rate, exact completion rate, number of completed root actions before timeout, decision wall time, and whether the treatment falls back because no incumbent completed.
- **Prediction:** positive mean regret reduction, without any decision exceeding 6,250 ms. The small, reused three-state sample is diagnostic only and cannot establish general strength.
- **Falsification:** the hypothesis fails on this cohort if treatment does not lower paired mean regret, produces any illegal move, disagrees with the full exact result on a completed solve, or exceeds the registered wall ceiling. Incomplete root-action bounds must never be reported as exact incumbent values.

## Correctness and resource controls

Add a deterministic unit regression for incomplete-result selection (completed incumbent preferred; absent incumbent uses legal max-score fallback), run focused Rust exact-endgame tests and Python exact/parity tests, then rebuild the release extension. Freeze implementation, runner, and runtime hashes before the nine paired timed decisions. Stop on first timing-gate violation. Keep champion/default, EX-182, benchmark thresholds, and promotion state unchanged.

## External provenance

Macondo manual, “Pre-endgame,” https://domino14.github.io/macondo/manual/preendgame.html (read 2026-11-11): documents exhaustive hidden-tile draw enumeration and its compute limits. Used only to delimit this experiment; no code copied. Macondo repository: https://github.com/domino14/macondo, GPL-3.0; no source transferred.
