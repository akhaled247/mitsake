# M951 preregistration: paired-world sampling matched match screen

## Question

Does common-world (`pair_trial_samples=true`) depth-two root sampling improve Mitsake's results or total thinking time against pinned Macondo v0.13.9 SIMMING compared with the frozen independent-world production mode, under the same 12-candidate × 8-trial search budget?

M950 found improved heldout candidate-ranking correlation and slightly lower decision time, but its selected-action utility interval included zero. M951 is a fresh exploratory game-level screen. It cannot promote a champion or change defaults. A passing screen only permits a fresh, independent seat-swapped confirmation.

## Frozen arms and matched conditions

- **Control (`independent_sampling`):** current frozen Mitsake native build, `pair_trial_samples=false`.
- **Treatment (`common_world_sampling`):** the same exact native binary, Python engine, move generator, evaluator, and search settings; `pair_trial_samples=true` is the only arm difference.
- Both use NWL23, WESPA rules, Macondo v0.13.9 SIMMING_BOT, the same panel, KLV assets, seed/state, and compute budget within each pair.
- Mitsake uses 12 candidates, eight serial depth-two trials per candidate, a 6,000 ms depth-two decision cap, and one native worker. Macondo uses four workers and the same pinned helper in both arms.
- Alternate arm order by seed. Freeze and pass source/binary preflight before invoking any seed.

## Seeds, budget, and safeguards

Reserve **20298091–20298110**, exactly 20 paired one-game clusters. These follow the retired M946 block. No retries or replacements. Stop at the first runtime, integrity, or matched-state failure; retire all uninvoked seeds. Do not inspect spreads, winners, scores, or per-arm outcomes until all 20 pairs pass integrity.

Use hard caps of **14,400 seconds per arm and 28,800 seconds total**. Any manual early stop for resource feasibility must use elapsed runtime/integrity data only and retire the whole block with outcomes unopened.

Integrity requires each panel, acting rack, seed, ordered candidate list, rollout depth, per-root trial count, rules, lexicon, binary, and helper call to match frozen expectations; both arms in each pair must begin with the same public state, acting rack, and ordered root IDs; no truncation, decision-cap fallback, or timeout is allowed.

## Outcomes and uncertainty

Primary strength outcome: common-world minus independent-world game spread, paired by seed. Report the mean and two-sided 95% paired t interval. Primary efficiency outcome: geometric mean total Mitsake thinking-wall ratio, with two-sided 95% log t interval and one-sided 95% upper bound. Also report score rate, per-arm absolute spread, decision latency, actual search work, and Macondo helper CPU and wall time.

The screen gate passes only if all hold: paired spread point estimate ≥0, its 95% lower bound >−35 points/game, treatment mean spread >−40, treatment score rate ≥0.20, and one-sided 95% upper thinking-time ratio ≤1.05. This is a screening gate only; failure means no confirmation or promotion. Passing permits consideration of an independent seat-swapped confirmation.

No tuning, interim outcome peeks, pooling with other experiments, or champion promotion. M950 is a diagnostic and contributes no game outcomes to this comparison.

## Interruption handling

The runner fsyncs an integrity-only row after each complete matched pair. Resume is allowed only from a clean prefix of complete `INTEGRITY_PASS` pairs with no partial cluster directory and while the original global wall cap remains. Any partial cluster retires the block; no arm or seed is retried or replaced. Outcome analysis remains forbidden until all twenty pairs pass integrity.
