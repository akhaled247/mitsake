# Session 175 — M-309 live forensic audit (2026-11-06)

## Disposition

M-309 was reframed from an EX-278 mechanism survey to a 24-hour diagnostic audit. Audit complete. EX-278 had been preregistered and partial scaffolding briefly started, then it was superseded before a completed implementation, release build, or panel use; seeds `20266139-20266168` are retired unused. Rung 13 remains blocked on frozen EX-182. This audit establishes no strength gain and does not clear rung 13.

## Evidence and integrity

Primary data were actual live panel JSON and telemetry from EX-263 and EX-264. Replays were excluded from outcomes because live/replay move sequences diverge substantially. Integrity checks covered continuous turn indices, player/agent and search-seat mapping, alternating order, 15×15 boards, board/score/bag continuity, nonterminal score deltas, search-relative spread, terminal events, panel final-score/spread agreement, and turn fields for hidden rack/bag-order/unseen-tile leakage.

| Court | Valid games / turns | Excluded games / turns | Mitsake decisions | Actual replies |
|---|---:|---:|---:|---:|
| EX-263 | 5 / 120 | 0 / 0 | 60 | 58 |
| EX-264 | 20 / 516 | 0 / 0 | 255 | 251 |

EX-263 and EX-264 are stratified because their courts differ. Opening opponent moves without a preceding Mitsake move are not counted as replies. No hidden rack identity or bag order appears in accepted traces.

## Findings

- EX-264: 17/20 games had at least one actual reply move the spread from a positive lead to zero or below (85%, Wilson 95% CI 64.0–94.8%). EX-263: 4/5 (report includes full interval).
- EX-264: 16/20 games had at least one 70+ reply (80%, Wilson 95% CI 58.4–91.9%); continuous reply scores had mean 32.77, median 26, p90 76, p95 84, max 116. EX-263 had 7/58 replies at 70+ (12.1%). The 70-point marker is retained for historical comparison, not optimized as a cutoff.
- EX-264: 16/20 games had adjacent actual reply scores summing to at least 100 (80%, Wilson 95% CI 58.4–91.9%). The full continuous pair-sum distribution is in the report.
- EX-264: 6 games entered bag≤14 ahead; 1 eventually lost. 14 entered behind; 12 eventually lost. EX-263: 3 entered ahead (1 loss), 2 behind (2 losses). These are game associations, not causal conversion estimates.
- Representative live swing: EX-264 seed `20265500`, turn 6, Macondo scored 116 after Mitsake's `L2 FAH` for 32; spread moved +13 to −103. Full examples are linked in the report.

The report ranks recurring lead loss, single large replies, and cumulative reply erosion. Game-level Wilson intervals are broad; 5-game EX-263 recurrence is especially uncertain. The findings are verified descriptions of live outcomes. Whether the prior Mitsake move exposed the reply, whether the position had a stronger alternative, and whether late choices were suboptimal are hypotheses.

## Limitations and next route

Telemetry does not record alternative candidate moves, their values, shared sampled worlds, or equal-compute per-alternative results. No live decision was reconstructed from replay; no hidden opponent rack was used or inferred. Recommendation: M-310 should design additional preregistered live data collection with candidate-level equal-compute evaluations on shared public-consistent sampled worlds before an intervention is chosen. Do not pool courts as a strength estimate.

## Artifacts

- Reproduction: `mitsake/scripts/m309_live_loss_audit.py`
- Report and corpus: `experiments/M-309_live_audit/`
- Routing: `AGENT_CURRENT.md`, `tasks/todo.md`, and `tasks/plan.md` point to M-310 data-collection design.
- Seed registry records EX-278 blocks retired unused.

## Session 175 correction and continuation

The EX-278 timing in the original disposition above was inaccurate: its preregistration was written and partial scaffolding briefly started before M-309 superseded it. The scaffolding was removed; no completed implementation, release build, or panel occurred. The seed ledger and current routing documents hold the corrected status. M-310 has since preregistered a separate observational collection on `20266169-20266188`; M-311 is active. This observation is not a strength trial and does not alter the post-EX-239 exploration policy. For future strength hypotheses after EX-239, use the approved integrated-package and expanded exploration budgets while preserving focused correctness/parity/release gates, project quality floors, matched-compute reporting, fresh seeds, and the frozen EX-182 promotion court.

The analysis script was executed to produce the corpus and report. No tests, strength panel, replay, move-selection implementation, weight tuning, or default change was run for this audit.
