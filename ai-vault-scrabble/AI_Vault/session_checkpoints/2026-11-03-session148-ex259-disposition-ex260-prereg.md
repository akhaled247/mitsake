# Session 148 — EX-259 disposition and EX-260 preregistration

Date: 2026-11-03  
Initiative: `NWL23-MACONDO-ELITE`  
Phase: `S-BELIEF-SEARCH-CORE`  
Ladder: rung 13 remains blocked; no promotion.

## EX-259 result

EX-259 corrected the EX-258 failure to charge draw-conditioned posterior inference against the rollout allowance. Focused tests passed 26/26 and full pytest passed 481 passed, 1 skipped after the correction. The change was Python-only; no Rust release build was needed for that correction.

| Arm | Seeds | Mean spread | 95% CI | Score rate | Wall |
|---|---|---:|---:|---:|---:|
| Treatment screen | 20265156–20265160 | +51.2 | −60.3..+162.7 | .60 | 1,392.9s |
| Control screen | 20265161–20265165 | +6.8 | −83.1..+96.7 | .20 | 669.2s |
| Treatment exploration confirm | 20265166–20265185 | −12.5 | −50.18..+25.18 | .30 | 6,712.8s |
| Control exploration confirm | 20265186–20265205 | −68.0 | −106.88..−29.12 | .10 | 5,890.6s |
| Hasty guardrail | 20265206–20265210 | +55.2 | −20.19..+130.59 | .80 | 441.9s |

The 20-game treatment-minus-control difference was +55.5 spread (approximate Welch 95% CI −0.4..+111.4), ambiguous and discovery-only. Treatment full-update fidelity was 198/212 (93.4%); mean Mitsake compute was 7,055.7ms per decision, with .7185 cap hits and 4,145ms median effective rollout cap. Control mean compute was 7,244.3ms per decision with .7026 cap hits. The harness did not expose opponent CPU or per-move compute. The treatment model was not promoted and remains a discovery candidate.

All 45 panel games were replayed: treatment 474 turns, control 489 turns, guardrail 117 turns. Exact live/replay spread agreement was 0/20, 2/20, and 1/5 respectively; mean absolute divergence was 92.0, 63.4, and 76.0 points. Panel JSON is authoritative. Detailed loss patterns and limitations are in [EX-259 results](../experiments/EX-259_draw_conditioned_budget_correction_results.md).

## Next registered mechanism

M-274 surveyed variance-aware bandit allocation and preregistered EX-260. Treatment uses UCB-V over the EX-259 draw-conditioned rack model; the matched control uses uniform root allocation with the same belief, 12-root cap, 48 trials, and 5,000ms configured rollout cap. The exploration court keeps a 6,000ms total decision limit and all EX-182 promotion gates unchanged. See [M-274 survey](../experiments/M-274_variance_aware_root_allocation_survey.md) and [EX-260 preregistration](../experiments/EX-260_ucbv_draw_conditioned_allocation_preregistration.md).

EX-260 seed blocks are registered in `docs/plan/benchmark-seeds.md`: treatment screen `20265211–20265215`, control screen `20265216–20265220`, treatment confirm `20265221–20265240`, control confirm `20265241–20265260`, and hasty guardrail `20265261–20265265`. Next fresh seed: `20265266`.

## Current routing

- Next task: M-275, implement EX-260 and validate UCB-V allocation, root/visit limits, posterior fidelity, and matched control.
- Keep the 8-hour effort ceiling, two-hour screen-arm caps, four-hour paired-confirm cap, required quality floors, and serial panel execution.
- Rung 13 clears only on a separate significant-win confirm using the frozen EX-182 court. Do not advance based on exploration results.
- Worktree remains dirty; do not commit unless requested.
