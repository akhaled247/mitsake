# Session 204 - paired-return confidence-sequence source review

## Research result

Reviewed three primary sources on anytime-valid and correlated-action inference:

- Howard, Ramdas, McAuliffe & Sekhon, *Time-Uniform, Nonparametric, Nonasymptotic Confidence Sequences*, Annals of Statistics 49(2), 2021, DOI `10.1214/20-AOS1991`; author preprint `https://arxiv.org/abs/1810.08240`. Their Theorem 4 gives a time-uniform empirical-Bernstein construction for bounded observations using predictable forecasts and a sub-exponential uniform boundary; the radius can benefit from low variance in paired action differences.
- Ham, Bojinov, Lindon & Tingley, *Design-Based Inference for Multi-arm Bandits* (2023), `https://arxiv.org/abs/2302.14136`. It gives design-based confidence sequences for means and pairwise mean differences under adaptive assignment, conditioning on finite potential outcomes, with bounded-reward and assignment-positivity assumptions. The exact CS requires predeclared minimum assignment probability and can scale poorly with horizon/range.
- Gupta, Joshi & Yağan, *Best-Arm Identification in Correlated Multi-Armed Bandits* (2021), `https://arxiv.org/abs/2109.04941`. C-LUCB needs valid pseudo-reward upper bounds on conditional arm means; correlation alone does not justify its pruning bounds. Mitsake has no such verified pseudo-reward model.

Candidate mechanism, **parked until M-369 disposition**: sample independent hidden-rack/rollout worlds; evaluate active root actions on shared worlds; maintain time-uniform empirical-Bernstein sequences on paired differences `D(i,j)`; eliminate `i` only when a familywise-controlled lower bound on `mu(j)-mu(i)` is positive. Compare at equal rollout cost against independent-arm confidence bounds and fixed uniform evaluation. This is distinct from EX-015/016, which tested CRN reuse itself without strength improvement; the new mechanism is paired-difference variance estimation plus anytime elimination. Familywise false elimination, simple regret, unresolved rate, and evaluations to identification are required outcomes. Risks include overly wide payoff bounds, K-squared comparisons, unmodeled tile dependence, and a simulator target that does not match match strength.

The direction is recorded as R-55–R-57 and appended to the research log/HY-M370 follow-up. It remains parked; no new Scrabble seeds, code, or algorithm result were produced in this source review. No external code copied.

## M-369 state and time

M-369 remains the next active task. Its provenance-frozen analyzer/tests remain verified and its fresh seeds remain untouched. Earlier M-368 serial collection lasted 8,623.95 seconds; a full M-369 cohort does not fit the remaining eight-hour hypothesis window, so do not start a partial block. M-369 must be recorded incomplete if the cap prevents completion. The clock conversion is unchanged: start 2026-11-07 19:37 America/Chicago = 2026-11-08 01:37 UTC; eight-hour cap = 2026-11-08 03:37 America/Chicago / 09:37 UTC (Chicago was already on CST at the start).

Next: preserve M-369 seeds `20266479-20266518` as unused if closing it incomplete; then only after disposition consider preregistering the paired-difference confidence-sequence synthetic calibration on deterministic synthetic RNG seeds. Keep EX-182, champion, production defaults and sealed M-301 unchanged.
