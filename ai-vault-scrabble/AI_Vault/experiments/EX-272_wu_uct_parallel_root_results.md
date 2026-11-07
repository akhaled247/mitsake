# EX-272 results — WU-UCT parallel root allocation

**Disposition:** Initial paired screens are invalid as a matched-compute comparison because the fixed arm evaluated more root candidates and more trial jobs than treatment. After correcting the shared root cap, the treatment screen was stopped early as clearly harmful after three completed losses. No confirm, guardrail, promotion, or strength claim follows. Rung 13 remains blocked; EX-182 remains the formal promotion court.

## Initial paired screen: protocol mismatch

Both initial arms used seeds `20265856-20265860`, pinned Macondo v0.13.8, Rust depth 2, the `equity_score_union` candidate pool, 5,750ms internal cap, 6,000ms total decision deadline, 250ms reserve, 12 requested candidates, 64 trials, and four workers. Treatment used `parallel_root_policy=wu_uct`; control used `parallel_root_policy=fixed`. The worktree was dirty; both panel JSON files report revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`.

| Arm | Spreads | Mean spread (95% CI) | Score rate | Search compute/decision | Completed jobs | Deadline >100ms late |
|---|---|---:|---:|---:|---:|---:|
| WU-UCT treatment | −144, −16, 0, +36, −49 | −34.6 (−94.54, +25.34) | 0.30 (1–1–3) | 1,628.5ms | 46,080 / 60 search decisions | 0 / 61 |
| Fixed control | −8, +36, −25, +26, +62 | +18.2 (−12.32, +48.72) | 0.60 (3–0–2) | 2,601.3ms | 63,859 / 58 search decisions | 3 / 58 |

The preregistration assumed `equity_score_union` returned exactly 12 roots. It can return more. WU-UCT assigned its fixed 768-job budget across the full union, while fixed control dispatched 64 trials for every returned root. Treatment completed exactly 768 jobs in each of 60 search decisions; control averaged about 1,101 jobs over 58 decisions. Control also had 1,229 depth-1 fallbacks, 3 cap-hit decisions, and a maximum deadline overrun of 2,028.3ms. Its turn-trace search-return p99 was 8,028.4ms; treatment p99 was 4,819.4ms. Mean search compute differed by 37.4% relative to control, far outside the ±5% gate. The paired spread differences were −136, −52, +25, +10, and −111, mean −52.8 (95% paired t CI −141.27 to +35.67); this paired statistic is diagnostic only because work was not matched.

`parallel_root_visits_total` also only reported the first 12 roots, hiding extra union candidates. The implementation now truncates the shared ranked pool to exactly 12 before either parallel policy samples or dispatches jobs. A focused Rust-backed integration test verifies exactly 12 roots, a 768-job budget, four-worker peak, and completed/fallback accounting for both policies.

## Replays of the initial screens

Both initial arms were replayed with their original pre-correction extension and court settings. The replay reran search and diverged from the clock-driven panels:

| Arm | Panel spreads | Replay spreads | Mean absolute spread difference | Sign differences |
|---|---|---|---:|---:|
| WU-UCT treatment | −144, −16, 0, +36, −49 | −95, +58, 0, +11, +54 | 50.2 | 2 / 5 |
| Fixed control | −8, +36, −25, +26, +62 | −2, +59, −25, +26, +78 | 9.0 | 0 / 5 |

The treatment replay contains 120 turns; control contains 125. Replay divergence is evidence of the harness's time-budget sensitivity, not a replacement for panel outcomes.

## Corrected replacement screen: early stop

Fresh seeds `20265886-20265890` were registered before code correction. The corrected candidate-pool cap passed release build, focused tests, scheduler fixtures, and the full pytest suite. The treatment then ran on seed `20265886` (−171), `20265887` (−16), and `20265888` (−64), losing all three games. The partial mean was −83.7, score rate 0.00 (0–3). This was clearly harmful under the post-EX-239 exploration policy's early-stop allowance, so the run was interrupted. Seed `20265889` had begun; its trace contains six turns and no terminal result. The fifth game was not started.

This is not a complete five-game screen: report no 95% CI and do not label it an official `crushed` classification. The paired fixed control was not run because it could no longer answer the preregistered matched-compute question. The treatment trace `traces/EX-272_treatment-screen-r1_20265886.jsonl` preserves all actual completed and partial turns. The screen block `20265886-20265890` is consumed; conditional confirms `20265891-20265910` and guardrail `20265911-20265915` are retired unused.

## Validation and artifacts

- Rust release extension built successfully after the correction.
- Rust scheduler unit: 1 passed.
- Focused rollout, panel, and replay tests: 68 passed; new exact-root/job-budget integration cases: 2 passed.
- Full pytest after correction: **507 passed, 1 skipped in 412.50s**.
- Original screen panel JSONs: `bench-external/EX-272_treatment-screen_20265856_5games.json`, `bench-external/EX-272_control-screen_20265856_5games.json`.
- Original actual turn traces: `traces/EX-272_treatment-screen_20265856.jsonl`, `traces/EX-272_control-screen_20265856.jsonl`.
- Original replay traces: `traces/EX-272-initial-treatment-replay.jsonl`, `traces/EX-272-initial-control-replay.jsonl`.
- Corrected partial treatment trace: `traces/EX-272_treatment-screen-r1_20265886.jsonl`.
- All runs used dirty source on top of HEAD `24f491e`; the recorded Git revision does not contain the implementation.

No EX-272 confirm, hasty guardrail, adoption, or rung advancement is authorized by these results. Next fresh seed remains `20265916`.
