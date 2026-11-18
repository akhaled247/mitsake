# M639 phase-aware posterior search disposition

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 2). **Disposition:** collection infeasible at the frozen arm cap; no strategy or strength inference.

## Frozen procedure and outcome

M639 preregistered a 20-game-per-arm paired screen on seeds 20270963-20270982 against Macondo v0.13.9 `SIMMING_BOT`, with a 1,200-second helper context, a 2,500ms total Mitsake decision deadline, the EX-182 move-search settings, and a 7,200-second cap per arm. The control used fixed T3 likelihood with 64-particle deadline-aware batches; treatment would use T6 only when both the observed opponent's pre-action bag and current bag were at least 10, and T3 otherwise. The control-batch amendment was frozen before either arm started.

The control reached its 7,200-second cap after 7,200.36 seconds. Its turn stream contains 203 rows across nine started games: eight complete games (seeds 20270963-20270970) and one partial game (seed 20270971, through turn index 12). The collector marked M639 `INCOMPLETE`, recorded `failed_arm=control`, and retired the full seed block. The treatment arm did not start. The control panel JSON was not produced; the helper log is empty. The active collector and Macondo processes exited at the cap.

This is a resource-feasibility result for the registered full-game court. The partial records are preserved but were not scored or analyzed. There is no paired spread, treatment exposure, compute ratio, or evidence for or against phase-aware rack inference. M639's substantive Belief-family hypothesis remains unadjudicated; the family streak advances to 2 under the research-diversity policy.

## Integrity and artifacts

- Preregistration: `M-639_phase_aware_posterior_search_preregistration.md`.
- Pre-collection amendment: `M-639_control_batch_protocol_amendment.md`.
- Implementation freeze: `M-639_implementation_freeze.json`, SHA-256 `e29d3a67f7662b7d0f9e4f402575fcf435b64ab9e27c92d773e943af23dbb3ba`.
- Collection manifest: `M-639_collection_manifest.json`, SHA-256 `5dc4e747234fff3f74de437c29465139ce57a93fc1452160651367da0524df41`.
- Preserved partial turn stream: `bench-external/M-639_control_20270963_20games_turns.jsonl`, 203 rows / 218,419 bytes, SHA-256 `7b6459a1fbb507fe4ec7b61ab389172d8673e8783a77aa6f8cfd8608d675c197`.
- Preserved empty control log: `bench-external/M-639_control_20270963_20games.log`.
- No complete control panel JSON, treatment panel, paired analyzer output, or score summary exists.

Retire all seeds 20270963-20270982, including completed games and the partial game. Do not score the partial trace, retry either arm, replace seeds, or infer a strength effect. No production default, champion, EX-182 baseline, or promotion status changed.

## Resource finding and continuation

Under this exact full-game configuration, eight games completed within two hours, so a 20-game arm is infeasible at the registered cap. M638's separate 16-ply diagnostic completed 40 games in 760.01 seconds under a 12-second Macondo context; these different workloads do not establish a strength comparison or justify changing M639's frozen court. Any future full-game screen needs its own preregistered and matched opponent/helper budget before seed reservation.

The required post-disposition three-family slate is `M-640_post_M639_research_slate.md`. After auditing prior results, it withdraws an overlapping score/equity policy mixture and routes M640 to Data/opponent characterization: held-out calibration of the leave-value coefficient in Macondo action likelihood. M640 has no reserved seeds or implementation yet; next fresh Macondo seed is 20270983.
