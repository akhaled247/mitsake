# M-372 results — paired vs independent confidence sequences

## Disposition

The paired CS used fewer evaluations than the independent-arm CS in all four gap-0.06 structures, with no observed false-best elimination and no simple-regret difference in those cells (all methods selected the best in 500/500 replicates). Paired savings were largest for same-sign common noise. At gap .02, every method used the full 8,192-evaluation budget; paired and independent selection was 99.6–100%, with regret differences near zero. This supports an efficiency signal for clear gaps in this bounded generator, not a general strength claim.

No false-best eliminations occurred in any method or cell. For each 500-replicate zero-event cell, the Wilson 95% upper endpoint was 0.762%. As in M-371, this is Monte Carlo calibration under the named generator, not a proof or Scrabble validation.

## Main outcomes

Mean action evaluations; paired-vs-independent regret delta is paired CS regret minus independent CS regret.

| Gap | Common fraction | Loading | Paired CS evals | Independent CS evals | Uniform evals | Paired regret delta (bootstrap 95%) |
|---:|---:|---|---:|---:|---:|---:|
| .02 | .5 | same sign | 8,192 | 8,192 | 8,192 | -0.00004 [-0.00012, 0.00000] |
| .02 | .5 | mixed sign | 8,192 | 8,192 | 8,192 | 0.00000 [-0.00012, 0.00012] |
| .02 | .9 | same sign | 8,192 | 8,192 | 8,192 | -0.00004 [-0.00012, 0.00000] |
| .02 | .9 | mixed sign | 8,192 | 8,192 | 8,192 | +0.00008 [0.00000, 0.00020] |
| .06 | .5 | same sign | 6,566.7 | 7,805.2 | 8,192 | 0.00000 [0.00000, 0.00000] |
| .06 | .5 | mixed sign | 7,404.2 | 7,804.0 | 8,192 | 0.00000 [0.00000, 0.00000] |
| .06 | .9 | same sign | 5,487.2 | 7,793.1 | 8,192 | 0.00000 [0.00000, 0.00000] |
| .06 | .9 | mixed sign | 7,070.7 | 7,793.9 | 8,192 | 0.00000 [0.00000, 0.00000] |

For gap .06, paired CS used 15.9% fewer evaluations than independent CS at common fraction .5 and 29.6% fewer at .9 under same-sign loading. Under mixed-sign loading, savings were 5.1% and 9.3%. Uniform always used the full budget. Regret remained zero for all methods in these four cells.

At gap .02, paired and independent CS did not stop early. Best-selection rates were 99.6–100% (paired) and 99.8–100% (independent); fixed uniform ranged from 99.4–100%. Regret differences were tiny and their intervals include zero except the .9 mixed-sign cell, where the small positive difference interval touches zero at its lower endpoint. This is not evidence of a meaningful strategic advantage.

## Interpretation and limits

- These results reproduce the expected mechanism: same-world differences cancel same-sign common noise and allow earlier separation when the true gap is clear. Mixed-sign structure reduces the savings, but did not reverse them in these cells.
- The comparison did not show improved move selection at equal maximum budget; the selected action was already correct in essentially every replicate. Benefits here are evaluation savings, not playing strength.
- There were 500 replicates per cell, 8 actions, two gaps, two common-noise fractions, and two loading patterns. Maximum was 8,192 action evaluations. RNG seed `3720001`; bootstrap seed `3720002`; 10,000 percentile resamples. Total wall time `640.020` seconds.
- No tile depletion, real rack distributions, board-state utility, adaptive world-generation artifacts, actual Mitsake rollouts, Macondo, or match strength were evaluated. The next stage must test whether Mitsake can produce correctly paired per-action outcomes from the same legal hidden-rack world and whether its payoff bounds are defensible.

## Provenance and reproduction

- Preregistration: [M-372 preregistration](M-372_paired_vs_independent_cs_preregistration.md).
- Artifact: [`M-372_paired_vs_independent_cs.json`](M-372_paired_vs_independent_cs.json).
- Script: `mitsake/scripts/m372_paired_vs_independent_cs.py`.
- Reproduce from `mitsake/`: `python scripts/m372_paired_vs_independent_cs.py`.
- No Scrabble seed ledger entries were consumed; no code was routed into production. Champion/defaults/EX-182 remain unchanged.
