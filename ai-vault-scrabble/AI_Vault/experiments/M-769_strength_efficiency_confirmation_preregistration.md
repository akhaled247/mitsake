# M769 preregistration: independent M752-package confirmation

**Status:** preregistered before seed invocation. **Purpose:** independent confirmation of strength and thinking-time efficiency; not a champion-promotion court.

## Relation to M768

M768 was invalidated after one completed cluster because its spread was exposed during an interim integrity probe. That cluster and the full seed block 20297208-20297239 are retired. No estimate, threshold, package, or implementation was tuned from that value. M769 uses the unchanged M768 candidate, metrics, and criteria on a fresh independent block. A serial runner will report only process status and integrity fields; outcome files will not be opened until the full cohort completes or an integrity stop occurs.

## Hypothesis and frozen package

The exact M752 16-worker package has positive general playing-strength advantage over pinned Macondo v0.13.9 SIMMING while consuming less aggregate decision wall across paired seat-swap games.

Mitsake: NWL23 Rust engine; 12 candidates from `equity_score_union`; 8 trials per root; depth 2; 6000 ms rollout cap; 16 workers; `legacy_fixed` parallel root policy; uniform depth-2 allocator; exact endgame threshold 6; remaining options at M755 defaults. Persistent halving workers disabled and root-work tracing unset. No paired halving or M760 treatment.

Opponent: pinned Macondo v0.13.9 SIMMING_BOT, NWL23, standard internal Stop99/endgame behavior, on the same 16-logical-CPU host. The 1800-second cluster watchdog is fault containment, not the opponent's thinking budget. Run serially; never enforce per-move time ratios against hypothetical choices.

## Seeds and collection

Use 32 fresh official seed clusters 20297240-20297271 inclusive, two seat-swapped games per cluster with agent racks preserved (64 games total). Validate and reserve the block before invocation. No interim outcome analysis, peeking, stopping, retries, or replacements. A failed cluster retires with its reason; retain all files. Minimum 28 valid clusters for a summary; fewer is feasibility-inconclusive. Run one cluster at a time and stop the cohort if process/helper CPU coverage or panel integrity fails. The collector progress log may contain seed, elapsed time, exit status, and integrity flags only; it must not print spreads, scores, wins, or game outcomes.

M755's four development clusters had paired-spread SD 61.84. With 32 clusters, the normal-cluster approximation gives 87.5% two-sided 5%-level power to detect the observed +35.125 mean. This is uncertain given the small development sample; M769 is still one fixed confirmation with no interim looks.

## Outcomes and fixed criteria

Primary strength outcome: cluster mean search-minus-Macondo spread across the two seat-swapped games. Report mean and two-sided 95% Student-t interval. Pass requires point mean at least +10 points per game and interval lower endpoint above zero.

Primary efficiency outcome: each cluster's total Mitsake decision wall divided by total Macondo decision wall over the same two games. Analyze cluster log ratios; report geometric mean and two-sided 95% t interval. Pass requires the one-sided 95% t upper bound of mean log ratio below zero. Process CPU is secondary. The joint research claim passes only if both primary criteria and all data integrity gates pass. This does not alter champion defaults, CONSTRAINTS.md, or formal promotion rules.

Retain completed legal fallback and cap-hit games in the analysis. Exclude only an entire cluster for frozen process, opponent, seed, seat-swap, rack-preservation, or trace-integrity failure; never exclude by score, win/loss, or elapsed time. Freeze source, binaries, lexicon, aggregator, and runner before the first M769 seed. Reproduction commands and exact hashes go in the freeze and disposition.
