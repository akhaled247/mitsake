# M916 exploratory screen results

## 2026-12-02 validity re-audit — supersedes the strength disposition below

A source audit after the screen found that the configured parallel rollout path (`parallel_rollouts=true`, allocator `uniform`, candidate pool `equity_score_union`) did not transfer completed parallel root visits into the union selector's `direct_counts`. Those counts stayed zero. The engine therefore retained its static-equity fallback instead of selecting from the rollout means. A direct reproduction on an M916 opening confirms that the unrepaired path reports zero visits/null means and picks candidate 0 despite completing all 192 rollout calls.

The raw M916 logs confirm the same defect in both arms: all candidate visit entries were zero across 1,148 fixed-arm candidate slots and 1,116 adaptive-arm slots; selected candidate index was 0 on all 61 instrumented searched decisions in each arm. The panels still record 9,184 fixed-arm and 8,928 adaptive-arm completed full rollout calls, with no fallback calls or cap hits. The treatment did not exercise rollout-value root selection, including the three decisions tagged depth six.

Therefore the spread and time figures below remain descriptive observations of those games, but the registered “crushed” stop, treatment comparison, and any inference about depth six are **invalid**. Do not run the 20-game confirmation from this screen and do not use these outcomes as strength evidence. The raw data and original frozen calculations remain unchanged. A future screen must gate on per-root visit totals matching completed full plus fallback calls and non-null means for visited candidates.

The bug is fixed in the current source: parallel results now supply realized visits to both direct selection counts and root telemetry. A direct post-fix reproduction records eight visits and a finite mean for each candidate, selects by those means, and the targeted parallel-selector regression passes.

All five paired seed clusters passed integrity. This is a five-game-per-arm development screen, not promotion evidence.

## Strength

| Arm | Mean spread/game | 95% cluster-t CI | W-D-L | Score rate |
|---|---:|---:|---:|---:|
| Fixed depth two | -34.4 | [-158.0, +89.2] | 2-0-3 | 0.40 |
| Adaptive depth six | -49.0 | [-160.8, +62.8] | 1-0-4 | 0.20 |

Adaptive-minus-control paired spread was **-14.6 points/game** (95% cluster-t CI [-88.0, +58.8]). The adaptive package met the preregistered crushed stop because its absolute mean spread was <= -40. Stop this package; do not run its 20-game exploration confirmation. The interval is wide and does not establish a comparative treatment effect.

## Thinking time and resources

| Arm | Mitsake thinking wall/game | Decision latency p50/p90/p95/p99/max (ms) | Full game wall/game | Mitsake panel CPU/game | Macondo helper wall/game | Macondo helper CPU/game |
|---|---:|---|---:|---:|---:|---:|
| Fixed depth two | 2,719 ms | 172 / 435 / 520 / 683 / 791 | 132.4 s | 13.0 s | 129.7 s | 511.5 s |
| Adaptive depth six | 2,812 ms | 178 / 449 / 563 / 699 / 758 | 286.2 s | 13.5 s | 283.4 s | 1,123.5 s |

Geometric Mitsake thinking-time ratio (treatment/control) was **1.051**, one-sided 95% upper bound **1.170**. Thus the treatment did not show lower thinking time. The helper's game-level CPU and wall totals were much higher in treatment because the two game trajectories led to different opponent decisions; these are reported separately and do not imply Macondo configuration changed. Macondo SIMMING used the same pinned binary, four-thread setting and internal `Stop99` in both arms.

The six-ply branch ran on all three eligible treatment decisions (unseen count 9–14); control had two eligible depth-two decisions. Both arms had zero depth-two fallback trials and zero cap hits. No strength, efficiency, or ladder claim is supported. The frozen aggregate, cluster effects and raw artifact hashes are in `analysis.json`; all raw turns, panels, helper traces and process records remain under `data/`.

## Post-screen position diagnostic (exploratory)

After the frozen analysis, I summarized recorded move scores to guide the next development hypothesis. Mitsake's played moves averaged 32.1 points in fixed depth two (62 plays) and 32.0 in adaptive depth six (63); Macondo's plays averaged 36.0 and 37.0 respectively. Mitsake made 8 and 7 seven-tile plays; Macondo made none in these ten short trajectories. Mitsake's candidate pool had median 18 roots (maximum 24) in both arms, consistent with the frozen cap. This small post-hoc sample cannot identify causation or distinguish move scoring from board-control effects; it does show that deeper continuation was rarely activated and did not raise Mitsake's observed score per play. The next package should investigate root ranking/board risk and trial allocation before extending late depth again. The per-move diagnostic is descriptive only and is not part of the frozen inferential analysis.

Follow-up on a fixed public-state sample: for search decisions 0 and 4 in each game, I regenerated every legal move and ranked the actual play by immediate score and current NWL23 KLV2 equity. Across ten sampled states per arm, mean point regret to the top-scoring move was 3.6 (median 1) for depth two and 2.5 (median 0) for adaptive six; mean equity regret to the current static evaluator was 1.77 and 1.20. Median legal move count was 333.5; the selected move's median current-equity rank was 7 and 6. These are descriptive ranks on two selected decision indices, not an oracle or paired causal comparison. They do not show a broad move-generation failure or a large static-equity miss. The next diagnostic should compare the treatment's estimated opponent replies/leave value with exact same-public-state alternatives, before spending more time widening roots or extending late depth. Raw positions and rankings: `posthoc_move_score_diagnostic.json`.
