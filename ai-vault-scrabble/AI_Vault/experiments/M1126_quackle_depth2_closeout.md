# M1126 closeout: depth-2 rollout vs Quackle Toronto

## Decision

**INTEGRITY PASS / NO ADVANCE / NO DEFAULT CHANGE.** Uniform rollout depth 2 narrowly improved the raw W/D count and mean spread against Quackle Toronto, but the paired result did not clear the prospectively registered strength gates. Do not retain this profile for strength promotion or change champion settings from this panel.

## Results

Forty matched seed clusters and 80 seat-swapped games per arm completed. Control depth 1 scored **43-0-37 W/D/L** (match points **0.5375**, mean spread **+24.4625**). Depth 2 scored **44-0-36** (match points **0.5500**, mean spread **+25.7625**).

Candidate-minus-control paired cluster effects:

- Match points: **+0.0125**; 95% paired cluster-bootstrap CI **[-0.1000, +0.1375]**.
- Spread: **+1.30 points/game**; 95% CI **[-25.475, +28.4625]**.
- The candidate missed the registered **+0.025** mean match-point bar and the CI lower-bound-greater-than-zero gate. Spread mean was nonnegative, but uncertain. No post-result criteria were changed.

## Clock and integrity

Independent audit passed all **160/160 terminal games**, **3,818/3,818 legal replayed decisions**, 80 paired clusters and all bilateral cumulative clocks. Maximum side-game wall was **18.110 s** of the 60 s allowance. Maximum single decision was **13.571 s**; the nominal 2 s dispatch is cooperative, not a hard per-turn cap, particularly around late exact search.

Charged full-game decision wall:

| Arm | Mitsake | Quackle Toronto |
| --- | ---: | ---: |
| Depth 1 | 232.129 s total; 2.902 s/game | 384.067 s total; 4.801 s/game |
| Depth 2 | 369.735 s total; 4.622 s/game | 381.884 s total; 4.774 s/game |

Depth 2 used **1.59×** Mitsake's control thinking wall while remaining inside the same cumulative clock. Quackle's charged time was nearly identical between arms. This is a fair equal-clock profile comparison, not an equal-compute comparison.

## Descriptive loss replay

A posthoc count of logged actions shows a recurring bingo gap on Mitsake losses: in the depth-2 arm, Quackle played **100 bingos / 434 moves (23.04 per 100)** on Mitsake-loss games while Mitsake played **49 / 423 (11.58 per 100)**. In control losses the counts were **95 / 452 (21.02 per 100)** for Quackle and **50 / 441 (11.34 per 100)** for Mitsake. Quackle also exchanged 29 times in depth-2 games vs 5 Mitsake exchanges; in control, 34 vs 2. These are outcome-conditioned descriptive counts, not causal estimates. They suggest that adding uniform reply depth did not close the rack-quality/bingo-production gap.

## Provenance

Quackle Toronto source `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, one thread; Mitsake four workers; local NWL23. Preregistration and frozen source/assets are recorded in `M1126_quackle_depth2_preregistration.md` and `M1126_candidate_freeze_manifest.json`.

Paired results: `M1126_paired_results.json`. Independent integrity and interval recomputation: `M1126_integrity_audit.json`. Posthoc action mix: `M1126_posthoc_diagnostic.json`. Durable per-arm progress, game summaries, actor-only traces, process logs and trace digests use the `M1126_control_*` and `M1126_depth2_*` prefixes. Runner, adapter and worker source copies are archived as `M1126_runner.py`, `M1126_adapter.cpp` and `M1126_worker.py`.

Seeds **20302171–20302210** are consumed after both complete arms and successful independent audits. This exploratory panel supports no champion adoption claim. Future work should diagnose replayable losses for mechanisms that improve rack quality or opponent replies, rather than simply adding depth under the same narrow trial budget.
