# EX-264 live reply-exposure results

**Disposition:** Observational exposure audit complete. It supports testing a candidate-level counterplay mechanism, but provides no treatment effect or rung evidence. The formal promotion gate remains frozen on EX-182.

## Panel outcome

The 20-game Rust `macondo-simming` panel completed without truncation in 3,570.2 seconds (59m 30s). The search seat went 7–13, score rate .35, with mean spread **−18.8** (95% CI **−54.54 to +16.94**). This is a one-arm data-collection panel, not a strength comparison.

Court: depth 2, 12 candidates, 48 requested trials, `equity_score_union`, 6,000 ms per decision, spread objective, uniform rack model, max-score reply, legacy transition/utility, exact endgame threshold 6. Mean search time was 4,437 ms per decision across panel diagnostics; 76/255 search decisions hit the rollout cap (.298). The panel used the opt-in EX-263 live turn observer.

Artifacts:

- Panel JSON: `bench-external/EX-264_live_reply_exposure_20265491_20games.json`
- Live trace: `traces/EX-264_live_reply_exposure_20265491.jsonl` (516 turns)
- Same-seed replay: `traces/EX-264_live_replay_20265491.jsonl` (500 turns, all 20 games)

## Live trace integrity

- All 20 games have contiguous turn indexes, correct seats, and terminal events. The live trace's final scores match every corresponding panel JSON game row.
- All 516 score, board, and bag-count transitions are continuous. Every logged move-score delta matches the game score transition; every board is 15×15.
- No rack identities or bag order were recorded. No live trace integrity errors were found.
- The panel contained 255 Mitsake decisions and 251 actual following Macondo replies; four games ended on a Mitsake move.

## Actual reply exposure

Across the 251 actual replies, mean reply score was **32.77** and median was **26** (90th percentile **76**). Thirty-three replies scored at least 70 points (13.1%); all 33 occurred when the opponent had seven tiles before replying. This is a descriptive grouping, not a threshold to optimize. In 69/251 replies (27.5%), the search-relative spread crossed zero. By phase, lead flips were 21/62 opening replies, 32/96 midgame replies, and 16/93 late replies.

These live observations justify a fresh candidate-level counterplay experiment. They do not set a response coefficient or scoring cutoff; EX-264's preregistration prohibited fitting either from these outcomes.

## Replay divergence

The replay completed all 20 seeds but reconstructed a different action sequence on most turns. Move notation agreed on 23.6% of the 500 matched turn indexes. Mean absolute spread divergence over matched turn indexes was 29.00 points. Final live/replay spreads had mean absolute difference **51.45** points and opposite signs in **5/20** games. Replay mean final spread was −10.25; live panel results remain authoritative. Do not use replay replies as actual exposure observations.

Replay was diagnostic only and used the same depth, candidate count, trials, candidate pool, 6,000 ms cap, threshold, objective, and rack model as the live panel.

## Reproduction

Live panel command, run from `mitsake` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-264 --macondo-opponent macondo-simming --base-seed 20265491 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 48 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-264_live_reply_exposure_20265491_20games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-264_live_reply_exposure_20265491.jsonl --overwrite
```

Replay command:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\game_timeline_replay.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-264_live_reply_exposure_20265491_20games.json --timeline-id EX-264-live-replay --jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-264_live_replay_20265491.jsonl --max-games 20 --rollout-depth 2 --trials 48 --candidates 12 --candidate-pool equity_score_union --ms-cap 6000 --exact-endgame-tile-threshold 6 --depth2-objective spread --opponent-rack-model uniform --overwrite
```

Panel JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`. The worktree was dirty, so this revision does not contain the telemetry implementation. EX-263's focused telemetry tests passed 7/7 before this panel; no pytest ran alongside the panel or replay. No Rust source changed for telemetry. No commit was made.

## Next

Proceed to M-282: survey a distinct counterplay-search mechanism, register fresh treatment/control blocks, preregister an integrated exploration package, then implement and test it. Use the post-EX-239 exploration limits (6,000 ms per decision, 8-hour effort, 2-hour per-screen cap, 4-hour paired-confirm cap); keep promotion on the frozen EX-182 court.
