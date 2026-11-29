# M768 preregistration: M752 package confirmation against Macondo SIMMING

**Status:** preregistered before fresh seed invocation. **Purpose:** independent competitive confirmation of a frozen package; not an official champion-promotion court.

## Hypothesis and selected package

M755 tested the M752 16-worker package on four exploratory seat-swapped clusters: mean paired spread +35.125, 95% cluster t interval [-63.28,+133.53], and aggregate decision-wall ratio 0.092. The sample was selected for follow-up as the best available package, but it did not establish strength superiority. M756-M760 examined alternatives without demonstrating a better strength/efficiency package.

Hypothesis: the exact M752 search package has positive general playing-strength advantage over pinned Macondo v0.13.9 SIMMING while consuming less aggregate decision wall per two-game seat-swap cluster. Falsify if the frozen spread or efficiency criterion fails, or if game/resource integrity fails.

## Frozen package and opponent

Mitsake: NWL23 Rust engine; 12 candidates from `equity_score_union`; 8 trials per root; depth 2; 6000 ms rollout cap; 16 rollout workers; legacy fixed parallel root policy; uniform depth-2 allocator; exact endgame threshold 6; all other options at the M755 defaults. `MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS=0`; `MITSAKE_SEARCH_TRACE_ROOT_WORK_NS` unset. No paired halving or other M759/M760 treatment.

Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, same NWL23 rules/lexicon, pinned executable/helper and standard internal Stop99/endgame settings. Both engines run on the same 16-logical-CPU host, in the existing serial two-game seat-swap harness. Do not cap Macondo by a helper watchdog as if that were its thinking budget; the 1800-second per-cluster watchdog is fault containment only.

## Seeds, design, and resource limits

Use 32 independent fresh official seed clusters, 20297208-20297239 inclusive, two games per cluster with opposite seats and preserved agent initial racks. This is 64 games with no interim analysis, stopping, retries, or replacement seeds. Validate all seeds against the repository's held-out seed guard and freeze the complete runner/source/opponent/binary/lexicon hashes before invoking any seed. Run clusters serially; each cluster has the frozen 1800-second watchdog. A failed/incomplete cluster is retired with its reason. Require at least 28 valid clusters for summary; below that the result is feasibility-inconclusive. The block is reserved in the seed registry and reservation artifact.

Development variance from the four M755 clusters was SD 61.84 points for paired cluster mean spread. Under a normal cluster model, n=32 gives approximately 87.5% two-sided 5%-level power to detect the observed +35.125-point mean. This estimate is uncertain because M755 has only four development clusters; M768 remains a single fixed confirmation with no peeking.

## Outcomes and advancement criteria

Primary strength outcome: per-cluster mean search-minus-Macondo spread across the two seat-swapped games. Report the mean and two-sided 95% Student-t interval across valid clusters. Strength criterion: point mean at least +10 points per game and the interval lower endpoint above zero.

Primary efficiency outcome: each cluster's aggregate Mitsake decision wall divided by aggregate Macondo decision wall across the same two games, using actual recorded decisions only. Analyze log ratios across valid clusters and report geometric mean plus two-sided 95% t interval. Efficiency criterion: the one-sided 95% t upper bound for mean log ratio is below zero (ratio below 1). Report CPU ratios separately as secondary resource evidence. Report game-total wall, W/D/L, cap/fallbacks, and decision-time distributions.

The combined research claim passes only if both primary criteria pass and integrity is valid. A result does not change the champion/default, replace CONSTRAINTS.md gates, or authorize promotion. No metric, threshold, sample, or exclusion may change after seed invocation.

## Integrity and failure handling

Require two completed games per cluster, exact seed and opponent metadata, seat swap and initial-rack preservation, valid full turn traces, observed Macondo helper count equal to traced Macondo calls, positive process CPU for both sides, valid collector process tree, and exact frozen Mitsake configuration. Keep cap hits and legal fallbacks in the analysis; do not drop a cluster for a poor outcome or slow decision. Exclude only the entire cluster for preregistered integrity failure, retaining its artifacts and reason.

Reproduction commands, artifact paths, and source/binary hashes are stored in the source freeze, seed reservation, sampler preflight, and cluster records. No other experimental seeds are reserved.
