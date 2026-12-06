# M946 preregistration: bagless root playout correction matched screen

## Question

Does the M936 exact terminal value for a root outplay with an empty bag change Mitsake's results or total thinking time against pinned Macondo v0.13.9 SIMMING under the established 12-candidate, eight-trial depth-two budget?

This is a fresh 20-pair exploratory screen. It cannot promote a champion or change defaults. A passing screen permits only an independently preregistered confirmation with fresh seeds.

## Frozen arms and matched conditions

- Control (`pre_m936`): native extension from the M935/M934-corrected build before M936's bagless root terminal branch; SHA-256 `51da85e6f92cd3ada77a3066caac47addfd4fe13a0e5ed5530512c4537177894`.
- Treatment (`bagless_terminal_corrected`): release extension with the M936 terminal branch; SHA-256 `c6cb0d391351a17ef9dd08969ee9c45cfd0b32d267bf4482fce6cfa9deb97895`.
- Same Python engine, panel, Macondo v0.13.9 SIMMING binary, NWL23 word list and KLV assets, WESPA settings, seed/state, and compute budget in each pair.
- Mitsake: 12 candidates, eight serial depth-two trials per candidate, 6,000 ms depth-two decision cap, one native worker. Macondo: four workers and the same pinned helper in both arms.
- Alternate arm order by seed. Freeze and pass source/binary preflight before invoking any seed.

## Seeds, budget, and safeguards

Reserve **20298071–20298090**, exactly 20 paired one-game clusters. These are fresh official seeds after all retired blocks through M945. No retries or replacements. Stop at the first runtime, integrity, or matched-state failure; retire all uninvoked seeds. Do not inspect spreads, winners, scores, or per-arm outcomes until all 20 pairs pass integrity.

Runtime sizing comes only from M945's integrity ledger, not its sealed match outcomes: four completed pairs averaged 828.0 seconds (13.8 minutes) each; 20 pairs project to 276 minutes. The registered hard caps are **14,400 seconds per arm and 28,800 seconds total**, leaving more than two hours of aggregate margin over that projection. Any manual early stop for resource feasibility must use only elapsed runtime/integrity data, must retire the entire block, and must leave all match outcomes unopened and unanalyzed.

Integrity requires each panel, rack, seed, candidate list, rollout depth, trial count, rules, lexicon, and helper call to match frozen expectations; both arms in each pair must begin with the same public state, acting rack, and ordered root IDs; no truncation, decision-cap fallback, or timeout is allowed.

## Outcomes and uncertainty

Primary strength outcome: treatment minus control game spread, paired by seed. Report the mean and two-sided 95% paired t interval. Primary efficiency outcome: geometric mean of total Mitsake thinking-wall ratio, with two-sided 95% log t interval and one-sided 95% upper bound. Also report score rate, per-arm absolute spread, decision latency, actual search work, and Macondo helper CPU and wall time.

The screen gate passes only if all conditions hold: paired spread point estimate ≥0, its 95% lower bound >−35 points/game, treatment mean spread >−40, treatment score rate ≥0.20, and one-sided 95% upper thinking-time ratio ≤1.05. This is a screening gate only; failure means no confirmation or promotion. Passing means consider an independent seat-swapped confirmation.

No tuning, interim outcome peeks, pooling with other experiments, or champion promotion. M937 prevalence and M944/M945 diagnostics contribute no game outcomes to this comparison.

## Interruption handling

The runner fsyncs an integrity-only row after each complete matched pair. Resume is allowed only from a clean prefix of complete `INTEGRITY_PASS` pairs with no partial cluster directory and while the original global wall cap remains. Any partial cluster retires the block; no arm or seed is retried or replaced. Outcome analysis remains forbidden until all twenty pairs pass.
