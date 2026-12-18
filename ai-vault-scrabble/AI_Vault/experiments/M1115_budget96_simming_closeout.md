# M1115 clock-safe budget96 versus phase-aware SIMMING

The paired external screen completed all 48 games across 12 independent seat-swapped seed clusters. All 48 game audits passed, with 1,174 turn records and no forfeits. A separate score/player-order check found zero public-view mismatches. The newly built native binary and pinned opponent assets are recorded in the source freeze. Development smoke was excluded.

| Arm | W–D–L | Score rate | Mean spread | Mitsake wall | Macondo wall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Champion | 15–0–9 | 62.5% | +56.25 | 31.095 s | 898.055 s |
| Budget96 | 15–0–9 | 62.5% | +53.50 | 211.314 s | 975.727 s |

Both actors had the same 60-second cumulative cap and one worker. Budget96 completed 25,008 depth-two trials. Maximum Mitsake per-game thinking wall was 3.653 s for the champion and 12.719 s for budget96. Budget96 used 6.80 times the champion's total thinking wall.

The registered paired match-point-rate delta was 0.000, 95% cluster bootstrap interval [−0.1667, +0.1667]. The exploratory positive-delta gate failed. Supporting paired mean spread delta was −2.75 points (post-run descriptive cluster bootstrap interval [−52.83, +43.00]). The champion's absolute score-rate interval was [0.4583, 0.7917] on this panel. The tested opponent profile remains a serious unresolved benchmark for reproducible superiority.

Evidence is in `M1115_formal_summary.json`, `M1115_formal_games.jsonl`, `M1115_formal_turns.jsonl`, the source freeze and the preregistration. Formal seeds 20301847–20301858 are consumed. No adoption or behavior change was made. M1038 remains held.
