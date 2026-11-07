# Session 155 — EX-264 live exposure audit and M-282 route

## Result

EX-264 completed its preregistered 20-game observational panel against `macondo-simming` on seeds `20265491–20265510`. Mean spread was −18.8 (95% CI −54.54..+16.94), score rate .35, 7–13; no rung inference. Total panel wall time was 3,570.2s with no truncations.

The live trace has 516 turns with no integrity errors: contiguous turns/seats, score and board continuity, final score agreement with panel JSON, 15×15 boards, and no hidden rack identities or bag order. It contains 255 search decisions and 251 following actual replies. Reply scores averaged 32.77 (median 26); 33/251 were at least 70, and 69/251 crossed the search-side lead through zero.

All 20 same-seed replays completed (500 turn rows). Replay is diagnostic only: move notation agreement 23.6%, matched-turn spread MAE 29.00, final spread MAE 51.45, and sign mismatch 5/20. This confirms replay sequences cannot label actual opponent exposure.

Full report: [`EX-264_live_reply_exposure_results.md`](../experiments/EX-264_live_reply_exposure_results.md).

## Route

- M-280 live telemetry implementation and EX-263 audit are complete.
- M-281 actual reply exposure audit is complete; EX-264 supports a distinct counterplay-search experiment but cannot set a threshold, fit a policy, or tune a coefficient.
- M-282 is active: survey a distinct mechanism, preregister EX-265 from fresh seeds, then implement and test under the owner-approved post-EX-239 exploration envelope.
- EX-265 blocks `20265511–20265565` are registered. Next fresh seed after those reservations: `20265566`.
- Rung 13 remains blocked. Promotion remains on the frozen EX-182 court. No default change and no commit.

## Verification and artifacts

EX-263's focused telemetry tests passed 7/7 before the EX-264 panel. The full panel and replay ran serially with no pytest overlap. No code changed in this result-disposition slice; no new test run. Panel JSON records HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree is dirty and this hash does not include telemetry changes.
