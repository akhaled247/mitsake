# Neural Reset O1 Simulation-Budget Allocation Screen — Preregistration (2026-12-31)

**Authority:** Phase 2 options memo (`NEURAL_RESET_PHASE2_OPTIONS_2026-12-31.md`,
option O1 ranked second after O0 confirmation) + owner approval of all
M stages. Prior-evidence record (per Critic review): M-749 (paired
sequential halving, equal 192 evaluations, 240 synthetic cases —
advancement failed practical threshold, no Scrabble inference), M-758
(parallel paired-allocation screen, invalid compute match), M-759
(fixed-root parallel allocation, mixed underpowered, no promotion),
RECONSIDERATION_2026-12-27 item 4 (rejects adaptive/sequential-halving
+ CRN as immediate seed route; M-1481 equal-work two-stage allocation
selected worse held-out reference value −0.356). Material difference
claimed for this retest: current depth-2 court (candidates=12,
trials=8) on real game positions, matched trials *and* clock,
terminal-spread evaluation over common worlds, and a strengthened
CI-lower-bound promotion rule (below). Execution requires Critic
acceptance of this difference. Hard boundaries:
Option H Phase 1 remains halted; no M2b Steps 1–2, no M3, no Phase 2/RL,
no old experiment-tree execution, Track A local NWL23 only, CPU-only,
≤1 core-hour screen budget. Execution starts only after Critic PASS on
this preregistration.

## Hypothesis

At matched total trials and clock, sequential-halving simulation
allocation (depth-2 search) chooses moves with higher terminal spread
than uniform allocation, because early trials eliminate weak candidates
cheaply and concentrate budget on contenders.

## Arms (fixed)

All arms: SearchAgent, 1000 ms total deadline, 100 ms reserve,
cooperative movegen, equity pool, exact endgame ≤6.

- **A (uniform allocation):** rollout_depth=2, candidates=12, trials=8,
  `search_depth2_allocator="uniform"`, `depth2_sequential_halving=False`.
- **B (halving allocation):** identical to A except
  `depth2_sequential_halving=True`. Total trials/deadline matched.
- **C (reference):** champion depth-1 court (candidates=6, trials=4,
  rollout_depth=1), reported descriptively (M0 pilot arm A analogue).

## Screen

- Roots: first 240 valid in `1880000001-1880000600` per Amendment 1
  (below; originally `...-1880000300`, extended after attempt 1 found
  only 154 valid roots in the 300-seed band). Fresh seeds, verified
  unused — an earlier draft band in the 1876xxxx range collided with
  m0_probes.py game seeds and is replaced; static prefixes plies
  cycling `(3,5,7,9,11,13)` by valid-root index; bag>=20, opponent
  rack>0, ≥2 guard-feasible top-six plays (score ≥ equity-top score,
  engine guard semantics) — Tier-1 screen discipline).
- Each arm chooses on the root view (agent seeds derived per root/arm,
  recorded in tool). Evaluation: 16 common public worlds/root
  `1880100001 + root_index*16 + w`; terminal spread/MP under static
  continuation for each arm's chosen move.
- Endpoints: paired spread delta B−A (allocation effect, primary),
  B−C and A−C (descriptive), MP deltas, switch rates, per-arm choose
  wall time (deadline compliance: max overrun recorded, must be 0).

## Gates (predeclared; MEME = minimum meaningful effect = +2.0 spread points)

- **Promote to powered H2H panel only if all hold:** B−A spread
  **clustered 95% CI lower bound ≥ +2.0** (lower-bound form of the
  MEME, strengthened from the Tier-1 point-estimate convention) AND
  B−C spread mean > 0 AND B−A MP mean > 0. CIs by game-seed clustered
  bootstrap (20,000 resamples, seed 1880200001) for all endpoints.
- **Prune:** B−A spread 95% CI upper < +2.0 or B−A mean ≤ 0 → stop
  allocation direction, report negative.
- Otherwise inconclusive: stop, report, no panel.

False-promotion / power calculation (predeclared): at 240 roots the
paired-diff SE is ≈ SD_diff/√240; using the conservative M0 H2H spread
SD 56.3 as an upper-bound proxy for the screen diff SD gives
SE ≈ 3.6, so the CI-lower ≥ +2.0 rule needs an observed effect
≥ 2.0 + 1.96·3.6 ≈ +9.1 to promote — under the null
P(promote) ≈ P(Z ≥ 2.5) ≈ 0.6% per screen (vs ~20–35% for the old
120-root point-estimate ≥ +2.0 leg, the winner's-curse failure mode
audited at M-1). Power if the true allocation effect is +10 spread:
P(observed ≥ 9.1) ≈ 60% at that SE. The screen diff SD will likely be
smaller than the H2H cluster SD (same roots/worlds), making both
numbers conservative; realized SE is reported with results.

Panel sizing if promoted: from M0 pilot SDs (spread SD 56.3 → 249
clusters for +10 at 80% power two-sided 5% via 2.80 factor; recompute
from screen paired SD before panel preregistration). Panel budget
requires separate signed cap (est. 249 clusters × 2 games × ~8 CPU-s
≈1.1 core-h at 1 s clock).

## Budget

Screen ≤1 core-hour (240 roots × 3 chooses × ≤1 s deadline + evals
≈ ≤15 min wall at 8 workers expected; measured process_time + wall
recorded).
Stop-and-report if exceeded. No engine code changes; flags only.

## Amendment 1 (2026-12-31, Critic PASS at 09d5c4e8)

Attempt 1 (frozen invocation, runner PASSed at 29b8b9b0) halted in the
parent root prefilter before any arm chose: only 154 valid roots in
`1880000001-1880000300` (~50% yield; 147 tied-floor guard-feasible
failures, 5 bag<20). No chooses, eval worlds, outcomes, or results
file (`NEURAL_RESET_O1_SCREEN_ATTEMPT1_REPORT_2026-12-31.md`).
Amendment accepted: root band extended — first 240 valid roots in
`1880000001-1880000600` (extension 1880000301-1880000600 verified
unused; Critic independent scan found 305 valid/600). Plies cycling
by valid-root index frozen as implemented. All other elements
(arms, eval seeds, bootstrap seed, gates/power, exact-0ms clock,
≤1 core-hour cap) unchanged. Diagnostic scan recorded here and in
the attempt report; unscored band reuse allowed since no outcomes
were observed. Runner scan limit updated to 600 and resubmitted for
implementation PASS before rerun.
