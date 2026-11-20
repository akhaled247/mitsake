# M747 disposition: conditional-rank coverage only helped in rank-reversal stress

**Date:** 2026-11-20. **Primary family:** Root candidate generation and action support (streak 1). **Outcome:** all 240 synthetic cases completed with integrity; stable/moderate advancement gate failed. No Scrabble feasibility or strength evidence.

## Registered results

The 240-root suite completed in 0.496 seconds; maximum observed RSS was 45,023,232 bytes. Focused correctness tests passed 4/4. Each arm selected 12 actions; each support received exactly 12x128 heldout values. The treatment included the static-equity anchor on every root.

| Regime | Treatment regret | Scalar top-12 regret | Treatment minus control | Paired case bootstrap 95% CI | Interpretation |
|---|---:|---:|---:|---:|---|
| Stable ranks | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | No headroom; control already includes the exact best action on every case |
| Moderate rank noise | 0.0020 | 0.0000 | +0.0020 | [0.0000, +0.0061] | Small adverse direction; no advancement |
| Rank reversal | 0.5298 | 3.1658 | -2.6360 | [-2.8127, -2.4612] | Large stress-stratum gain, outside the joint advancement criterion |

Pilot top-3 pair coverage increased from 0.8870 to 0.9518 in Stable, 0.7357 to 0.7992 in Moderate, and 0.8708 to 0.9091 in Rank Reversal. Despite broader coverage, it did not improve action support where the scalar control already captured the oracle move. The strong Rank-Reversal result is an anomaly worth preserving, but it cannot replace the preregistered Stable/Moderate gates.

## Interpretation

Reject advancement for this conditional-rank selector on the registered general regimes. The experiment indicates that rank coverage changes the support, but does not create value when static pilot ranking already retains the best action. Under synthetic pilot/deep rank reversal, the coverage-plus-anchor support sharply reduces regret. This may indicate a robustness mechanism for badly misspecified pilots, or it may be an artifact of the deliberately inverted proxy. A follow-up must first establish whether real Scrabble pilot/deep rankings show comparable mismatch; do not tune the selector on this suite.

All cases 0-239 are consumed and retired. No Scrabble states, hidden racks, Macondo seeds, M744 fixtures, or M746 values were used. No default, champion, EX-182 court, benchmark, or promotion threshold changed. Root-support family streak is 1. The next new experiment requires a fresh three-family slate.

## Artifacts

- Selection: `M-747_post_disposition_three_family_slate.md`
- Preregistration: `M-747_conditional_rank_coverage_preregistration.md`
- Freeze: `M-747_implementation_freeze.json`
- Results: `M-747_tier1_results.json`
- Reproduction (suite consumed; do not rerun): from `mitsake/`, `.venv/Scripts/python.exe -m pytest tests/test_m747_rank_coverage.py -q`, then `.venv/Scripts/python.exe -m scripts.m747_run_tier1`
