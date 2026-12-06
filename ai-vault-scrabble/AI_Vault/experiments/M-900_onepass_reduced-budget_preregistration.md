# M900 preregistration: cached one-pass ranking at lower game-time budget

**Registration date:** 2026-11-30. **Status:** preregistered development screen, not a promotion study. No result has been collected for the reserved block.

## Question and source-backed mechanism

The 2026-11-28 asset-free fixed-budget profiles found that the cached one-pass `equity_score_union` ranker preserves complete root support while spending less time ranking and completing more depth-2 trials. The reduced-budget profile compared a 500 ms repeated-equity path with a 400 ms cached one-pass path. M900 asks whether that package retains competitive decisions against Macondo SIMMING on fresh complete games while reducing Mitsake's total decision time.

The baseline path is the previous stable comparator: `cmp_play_rank` recomputes static equity during ordering. The treatment computes each root's equity once while maintaining both equity-top and score-top support in one deadline-bounded scan. The treatment also receives a 20% smaller total decision cap, matching the preceding synthetic comparison.

## Frozen arms

Both arms use the same source revision, NWL23 distribution, WESPA double going-out scoring, pinned Macondo v0.13.9 `SIMMING_BOT`, initial deals, four simulation threads for Macondo, one serial Mitsake search process, and all search settings except the ranker mode and total decision budget:

| Setting | Control | Treatment |
|---|---:|---:|
| Equity ranker | Recompute equity in comparator (pre-cache path) | Cached one-pass `equity_score_union` |
| Total Mitsake decision deadline | 500 ms | 400 ms |
| Deadline reserve | 125 ms | 100 ms |
| Candidates / trials | 12 / 16 | 12 / 16 |
| Rollout depth / rollout cap | 2 / 6,000 ms | 2 / 6,000 ms |
| Candidate pool / utility | `equity_score_union` / spread | Same |
| Exact empty-bag threshold | 6 tiles | 6 tiles |
| Macondo SIMMING threads | 4 | 4 |

Native warm-up is enabled before timed play in both arms. Mitsake remains serial to match the one-pass fixed-budget transfer profile; games run sequentially on the same five-core Intel Xeon Platinum 8573C cloud host. We report actual decision wall, Mitsake process CPU, Macondo helper CPU and whole-game wall separately. This matches host and opponent resources across the arms; the treatment's lower decision-time cap is the registered intervention.

## Pairing and collection

Reserve eight fresh seed clusters, 20297488–20297495. Each arm plays two complete games per cluster with seats swapped. Agent racks and the ordered remaining bag are preserved across the seat swap and checked across arms at each game index. Arm order alternates by cluster, control first on even cluster indices and treatment first on odd indices. The fixed valid Macondo master-seed hash is recorded in the runner and source freeze. The first launched panel process consumes its cluster seed.

Maximum collection is 32 games. Require at least seven fully valid clusters for an aggregate. Stop at the first integrity failure, 1,900 seconds per arm, or eight hours total. No retry, replacement, seed reassignment, partial-cluster outcome inspection, or outcome-based stopping is allowed. If integrity fails, retire the entire reserved block and preserve raw partial output.

## Frozen outcomes and gates

The independent unit is the seed cluster. For cluster *i*, define `delta_i` as the treatment's mean spread across its two games minus the control's mean spread across its two games. Report the arithmetic mean and two-sided 95% Student-t interval across valid clusters. The comparative strength gate is noninferiority: one-sided 95% lower confidence bound for mean `delta` must be greater than -5 points per game. A result that misses this gate is a no-go for this package; an interval spanning the margin is inconclusive.

Treatment must also beat Macondo in absolute game spread: mean treatment spread at least +10 points/game and two-sided 95% Student-t lower endpoint above zero. This is a development screen against rung 13, not promotion.

For total thinking time, sum Mitsake's actual full-decision wall milliseconds within each game, average the two seat-swapped games within each cluster, then calculate the paired cluster log ratio treatment/control. Require the one-sided 95% Student-t upper confidence bound for the geometric mean ratio to be below 0.90. This demands evidence of at least a 10% reduction. Also report total Macondo helper decision wall, helper CPU, Mitsake CPU, full-game wall, completed depth-2 trials, fallbacks, cap hits, deadline overruns, and win/draw/loss counts.

No champion/default change is authorized. Passing these gates only justifies a fresh independent confirmation against the existing champion and applicable ladder. Analyze once after all collection is complete or a frozen stop; never tune on these games.

## Integrity and provenance gates

Before any seed dispatch, freeze this protocol, runner, changed Python files, native extension, Linux Macondo helper and shell, Macondo NWL23 KWG/KLV2, Mitsake NWL23 text lexicon, master-seed hash, toolchain and machine metadata. Run the seedless preflight and assert both SearchAgent configurations differ only in the registered ranker mode and deadline/reserve. The panel must report NWL23, the exact Macondo v0.13.9 SIMMING opponent, four scheduled games per cluster, zero truncated games, all games complete, exact helper-process-to-Macondo-turn coverage, all successful helper exits, and identical initial rack/bag fingerprints across arms and seats. Any failure stops the study before outcome analysis.

M865–M867 Linux records in the quarantine directory used colliding experiment IDs; those outputs are excluded. Their attempted seeds 20297485–20297487 are retired. M900 uses only 20297488–20297495.

## Analysis and resource limits

Report all per-cluster observations and Student-t intervals, not only p-values. No game-level rows are treated as independent replicates. The eight-cluster screen may be underpowered for modest effects; wide intervals mean inconclusive. The treatment-control result does not establish equal CPU budgets; actual CPU is reported separately. The absolute treatment comparison to Macondo is also bounded to this single opponent, lexicon, machine and frozen configuration.

Macondo source is used as a behavioral reference only; no Macondo source code or lexicon data is copied into Mitsake. The local NWL23 export is used only for engine-development evaluation under the repository's attribution and scope.
