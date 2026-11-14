# M476 results: native deadline-aware rack posterior screen

**Disposition: compute gate failed; no exploration confirmation.** M476 used the M406 single-call deadline-aware posterior implementation on fresh seeded games. All ten games completed and the outcome was non-crushing by the frozen screen rule, but treatment used +10.69% more mean total Mitsake decision compute per game, outside the registered ?5% window. Retire the conditional confirm and guardrail seeds. No strength or promotion claim.

## Frozen design and provenance

Control sampled opponent racks uniformly. Treatment used 64 public-consistent rack particles, normalized tau-3 likelihood, one deadline-aware native call capped at 500ms, and uniform fallback when the posterior was incomplete. Both used the same Rust depth-2, 12-candidate, 48-trial, 6,000ms whole-decision clock, 250ms reserve, warmup, seeded Macondo v0.13.8 SIMMING_BOT helper, 16 threads, seat schedule, and seeds `20268148-20268152`. The combined supervisor finished in 3743.4s (7,200s cap), with both arm exit codes zero.

The post-panel M310 trace audits found no legality, unseen-tile, or harness errors and selected 20/20 positions in each arm. They completed 17/20 control and 19/20 treatment position analyses; the remaining 3 and 1 positions hit the registered 6,000ms diagnostic cap. Candidate-pool coverage was 20/20 in each arm. These incomplete rank diagnostics are retained and are not treated as complete estimates.

## Results

| Measure | Control | Treatment | Frozen screen criterion |
|---|---:|---:|---|
| Games complete | 5/5 | 5/5 | both 5/5; pass |
| W-D-L | 3-0-2 | 1-0-4 | report |
| Score rate | 0.60 | 0.20 | treatment >0.15; pass |
| Mean spread | -1.6 | -23.4 | treatment >-40; pass |
| Search decisions | 60 | 63 | descriptive |
| Mean total Mitsake decision compute/game | 52570.4 ms | 58188.4 ms | ?5%; **fail (+10.69%)** |
| Maximum Mitsake decision | 5972.5 ms | 5964.2 ms | <=6,000ms; pass |
| Mitsake decisions over 6,000ms | 0 | 0 | zero; pass |
| Truncated games | 0 | 0 | zero; pass |

Paired treatment-minus-control spreads by seed were [-116, -19, 182, -70, -86]; mean -21.8 points. The sample is small and noisy; the paired mean is not evidence of improved strength. Treatment recorded 53 posterior updates, 3,524 proposed particles, 10 explicit uniform fallbacks, and 13.524s total posterior time. The posterior implementation remained opt-in.

## Interpretation

M406's feasibility result did not carry through to matched aggregate compute in this fresh panel. The treatment missed the unchanged M402 compute gate by 10.7%, so its spread is ineligible for equal-compute strength interpretation. Treatment cleared the non-crushing and score-rate screens, but that does not permit confirmation under the frozen rules. No default, champion, or EX-182 change.

The result does not isolate whether the remaining mismatch comes from posterior cost, greater depth-2 cap-hit frequency, or game-length differences. Per-game treatment compute exceeded control on all five paired seeds; treatment also used three more search decisions overall. Do not tune particle count, posterior budget, or screen thresholds on these seeds. Any follow-up needs a materially new compute-allocation mechanism and fresh registration.

## Artifacts and reproduction

- Preregistration: [`M-476_native_deadline_posterior_screen_preregistration.md`](M-476_native_deadline_posterior_screen_preregistration.md)
- Seed reservation: [`M-476_seed_reservation.md`](M-476_seed_reservation.md)
- Freeze: [`M-476_implementation_freeze.json`](M-476_implementation_freeze.json)
- Raw panels, traces, logs, supervisor: [`M-476-panel/`](M-476-panel/)
- M310 audits: `M-476_control_M310_audit.json`, `M-476_treatment_M310_audit.json`
- Exact screen and audit commands are in the preregistration.
