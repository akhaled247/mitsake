# M-389 ? candidate-support results

## Disposition

**Candidate-support improvement gate failed.** The 48-candidate paired-sequential arm had higher observed regret than the 12-candidate arm, but the registered interval crosses zero. This does not establish that a wider pool is harmful; it provides no evidence that widening helps under the tested schedule.

## Integrity and completion

The fixed M-386 public-root cohort produced 32 complete paired analyses and eight timeouts, with no errors. The registered minimum was 30 and the timeout allowance was not exceeded. Each complete root used exactly 96 discovery evaluations per arm, and the 64-world holdout scored all 48 candidates. Rust/Python candidate ordering and legality checks passed. Summed root-analysis time was 1966.2s. The M-310 audit passed. M-386 panel outcomes, game scores, hidden racks, and future draws were not loaded or used. The raw timeout reason text says ?M-388? because M-389 reused its frozen helper; the active cap was still the preregistered 120 seconds and this label did not affect eligibility or analysis.

## Primary result

Wide48 minus narrow12 mean holdout regret was **1.451 points**, root-bootstrap 95% CI **[-0.618, 3.730]** (10,000 resamples, seed `3890001`). The gate required mean ? ?1 and upper CI endpoint < 0; it failed.

| Arm | Mean regret |
| --- | ---: |
| Narrow 12 candidates | 2.919 |
| Wide 48 candidates | 4.371 |

The wide-pool finite holdout oracle selected a candidate outside the narrow 12 on 9.4% of complete roots. This is descriptive and noisy because it is the maximum over 48 candidates using only 64 worlds. The paired selected-action contrast uses a separate discovery stream and common holdout values; its uncertainty is reported above.

## Interpretation and next question

Under this low fixed budget, spreading sequential elimination over 48 candidates did not improve selection relative to concentrating it on 12. The observed wide-pool regret was larger, but the interval includes zero. Candidate support was a plausible bottleneck, yet simply widening the pool dilutes samples. A next mechanism should protect the narrow-pool incumbent while spending a small, explicit budget on outside-pool challengers. Test that as a new hypothesis on public states; any positive result requires fresh-position confirmation.

M-389 tests bag-positive hidden-rack depth-2 selection, unlike M-367/M-368's empty-bag endgame breadth experiments. It remains a same-state mechanism diagnostic, not game-strength evidence. M-380 remains stopped; champion/default/EX-182 unchanged.

## Artifacts

Raw roots and progress journal, frozen preregistration/implementation, and `M-389_candidate_support_analysis.json` are preserved beside this report. No game seeds were used.
