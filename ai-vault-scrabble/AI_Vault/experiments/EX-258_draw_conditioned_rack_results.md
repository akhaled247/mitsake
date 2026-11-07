# EX-258 results — exact own-draw-conditioned rack proposal

**Status:** five-game screen crushed; fidelity and decision-budget gates also failed. Rung 13 remains blocked.  
**Panel artifact:** `bench-external/EX-258_treatment_scrun_20265101_5games.json`  
**Timeline artifact:** `traces/EX-258-treatment-seed-block.jsonl` (114 turns, all five seeds)  
**Git revision recorded by panel:** `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; worktree dirty, so the recorded revision does not include the EX-258 implementation.

## Screen result

Treatment seeds `20265101–20265105` completed all five games in 1,595.8 seconds. Mitsake scored one win and four losses (score rate `0.20`); mean spread was **−65.2**, with **95% CI [−127.0, −3.4]**. This meets the registered five-game crushed screen rule (mean `<= −40`). It does not promote or clear a rung.

The exact proposal did not meet its fidelity gate: only **42/49 eligible updates (85.7%)** produced all 128 particles within the 3,000ms inference budget, below the required 90%. It did produce a posterior on all 49 eligible transitions; six generic fallbacks were five opening decisions (`no_previous_action`) and one transition with no observed opponent play.

No matched control, exploration confirm, or guardrail ran.

## Compute and posterior diagnostics

- Search decisions: `55`; depth-2 cap hits: `31` (`0.5636`).
- Posterior inference used `104.74s` total, about `2.14s` per eligible update. The 49 updates returned 5,978 total particles versus 6,272 at the 128-particle target.
- Mean measured Mitsake compute was `7,701ms/decision`. All effective rollout caps remained `6,000ms` (median and p90), because the EX-258 wiring failed to subtract posterior inference time from the rollout cap. The screen therefore exceeded the registered 6,000ms decision budget and cannot be treated as a budget-compliant strength comparison.
- Posterior ESS summed to `4,705.45` across updates (mean about `96.0`).
- The previously verified suite remains green at this implementation: focused suite `37 passed`; full pytest `480 passed, 1 skipped`. No Rust files changed for this package.

The implementation had two failures: 7 updates exceeded the particle-completion gate, and posterior time was accidentally added on top of the full rollout cap. The second is a concrete wiring defect. EX-258's strength result is still a crushed result for its registered treatment screen, but it is not a valid comparison at the specified total compute budget.

## Replay patterns

Replay results diverge from live panel scores under time-budget nondeterminism. The live JSON remains authoritative. Replayed opponent high-score turns include:

1. Seed `20265101`: `OPERaTE` for 86, `OZONE` for 72, and `VINDALOO` for 74.
2. Seed `20265102`: `TORRIDEr` for 77 and `SPLiNTS` for 73.
3. Seed `20265103`: `CABEzONE` for 94 and `ALIENATE` for 71.
4. Seed `20265104`: `SUBADAR` for 92, `NIPPIEsT` for 63, and `ALINERS` for 70, despite the live panel's only positive spread (+47).
5. Seed `20265105`: `SOLDiERY` for 80, `INTINES` for 68, and `OXTER` for 69.

The traces show repeated opponent high-scoring plays in losing replay games, while the current aggregate evidence does not establish that the inferred rack posterior changed root decisions enough to prevent them.

## Decision and seed disposition

Close EX-258 as **crushed**, with an additional inference-fidelity failure and a total-compute wiring defect. Do not run its conditional control or confirms. Retire unused EX-258 reservations `20265106–20265155`; no seed may be reused. The next fresh seed starts at `20265156`.

A corrected implementation pass is registered separately before any further panel. It will charge posterior inference against the rollout cap and use a bounded 3,500ms inference allowance to target the 90% full-particle gate. Its outcome remains discovery evidence; official promotion still requires a fresh, locked EX-182 confirm with mean spread at least `+8` and 95% CI lower bound above `0`.
