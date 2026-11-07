# EX-271 preregistration — rack-point control variate

**Status:** preregistered before implementation and panels. Seeds were registered first in [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md).

## Hypothesis and intervention

Use the exact expected opponent-rack face-point sum as a control variate for per-candidate uniform-rack rollout values. For sampled opponent rack `r` of size `k`, let `X(r)` be its total tile face points and `mu_X = k * sum(face points in unseen bag) / unseen tile count`. Treatment adjusts raw net point-differential rollout value `Y` to `Y_cv = Y + X(r) - mu_X`, a fixed coefficient of −1 in `Y - beta * (X - E[X])` notation. Since racks are sampled uniformly without replacement, `E[X]=mu_X` exactly and `E[Y_cv]=E[Y]`. The mechanism adds no move generation and no extra random samples.

The primary hypothesis is that the fixed correction reduces mean per-candidate rollout-mean variance by at least 10% and improves strength versus `macondo-simming` at matched compute. Candidate variance is a mechanism diagnostic; it does not substitute for panel advancement criteria. No coefficient fit, rack-model change, objective change, or trial-count retune is allowed.

## Courts

**Treatment:** Rust, depth 2, 12 candidates, 64 trials/candidate, `equity_score_union`, four-worker parallel uniform-rack rollouts, max-score replies, legacy utility/transitions, spread objective, exact endgame threshold 6. Enable only `--search-rack-point-control-variate`.

**Control:** identical EX-270 uniform parallel court and timing settings with raw rollout values; omit the control-variate flag. Both arms retain the 250ms finalization reserve and cooperative GADDAG deadline: 5,750ms internal cap and 6,000ms end-to-end deadline. Treatment and control use the same paired seed blocks and run serially.

## Seeds and runtime limits

| Panel | Seed block | Limit |
|---|---:|---:|
| Paired treatment/control screen | `20265826-20265830` | 5 games per arm; max 2h each, serial |
| Paired treatment/control exploration confirm | `20265831-20265850` | 20 games each; only if eligible; combined max 4h |
| Treatment guardrail vs `macondo-hasty-cgp` | `20265851-20265855` | 5 games; only after eligible screens/confirms |

Any started panel consumes its registered block. Do not use retired EX-270 blocks. Next fresh seed after these reservations is `20265856`.

## Decision gates

- A 5-game screen is crushed if treatment mean spread `<= −40` or score rate `<= 0.15`; no exploration confirm follows.
- Correctness/fidelity gates before confirm: exact expected-rack-point formula and tiny-bag enumeration; Rust/Python parity for native move generation; panel and replay flag propagation; no tile/state/illegal-move failures; raw and adjusted sample means agree within the preregistered estimator tolerance on exhaustive fixtures.
- Compute/deadline eligibility: treatment and control mean actual search compute within 5%; both p99 return times `<= 6,100ms`; no more than 1% of search decisions per arm more than 100ms late.
- A 20-game exploration confirm requires complete, non-crushed, compute-eligible screens and all correctness gates. Report each arm's mean spread and 95% CI, score rate, paired seedwise spread delta and 95% CI, actual search compute, cap-hit/fallback rate, completed worker jobs, control-variate covariance and variance ratio, deadline distribution, exact endgame diagnostics, and replay divergence.
- Significant-win exploration results do not clear rung 13. Formal promotion remains frozen to a separately preregistered EX-182 confirm: mean spread `>= +8` and 95% CI lower `> 0`.

## Preregistered commands

Treatment screen:

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-271-treatment-screen --macondo-opponent macondo-simming --base-seed 20265826 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 5750 --search-total-decision-deadline-ms 6000 --search-cooperative-movegen-deadline --search-decision-deadline-reserve-ms 250 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-exact-endgame-tile-threshold 6 --search-parallel-rollouts --search-rack-point-control-variate --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-271_treatment-screen_20265826_5games.json --overwrite --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-271_treatment-screen_20265826.jsonl
```

Control uses the same command and seeds, changes the experiment/output names to `EX-271-control-screen`, and omits `--search-rack-point-control-variate`. Confirms use the same paired court and seed block with `--games 20`; guardrail changes the opponent/output names and uses seeds `20265851-20265855`.

## Provenance

Mechanism source: Veness, Lanctot, and Bowling, [“Variance Reduction in Monte-Carlo Tree Search” (NeurIPS 2011)](https://proceedings.neurips.cc/paper/2011/file/d736bb10d83a904aefc1d6ce93dc54b8-Paper.pdf). Scrabble score-differential grounding: González Romero et al., [*A Novel Computer Scrabble Engine Based on Probability*](https://upcommons.upc.edu/bitstreams/1339ae43-3d65-4015-8e11-3689e5572b23/download), and Katz-Brown/O’Laughlin, [“How Quackle Plays Scrabble”](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html). No upstream code or data tables are copied. See [`M-294`](M-294_control_variate_survey.md).
