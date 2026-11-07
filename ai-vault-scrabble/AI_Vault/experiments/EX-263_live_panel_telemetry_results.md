# EX-263 results — live panel telemetry

**Disposition:** Telemetry integrity gates passed. The panel is observational and makes no strength claim.

## Panel

Five games ran on the frozen EX-182 court against `macondo-simming`: depth 2, 1,200 ms cap, 12 candidates, 8 trials, `equity_score_union`, spread objective, uniform rack model, exact endgame threshold 6. All games completed in 850.2 seconds, below the two-hour cap. Results were 2–3, mean spread **+37.60** (95% CI **−68.79 to +143.99**), score rate .40. This is data-collection output, not a strength result.

Panel JSON: `bench-external/EX-263_live_telemetry_20265486_5games.json`. Live event stream: `traces/EX-263_live_telemetry_20265486.jsonl`.

## Integrity audit

- 120 event rows cover all five games, with contiguous per-game turn indexes and the correct alternating player/agent and search-seat assignments.
- All 5 final logged score pairs and search spreads match the actual panel JSON. Every row's score-before and board-before match the prior event's score-after and board-after. Move-score deltas match the game transition.
- Every board snapshot is 15×15. No rack identities, bag tile identities/order, or hidden-rack fields are recorded.
- The stream contains 60 actual search decisions and 58 actual opponent replies; two games ended on the search move, so no next reply existed for those final turns.
- Search decisions averaged 1,036.1 ms in the event stream. The first recorded decision took 2,028.9 ms including chooser overhead; panel aggregate search diagnostics separately report 1,035.981 ms mean rollout time and .40 cap hits.

## Actual reply exposure in this five-game sample

Among the 58 observed replies, mean opponent score was **33.03**. Seven replies scored at least 70 points (12.1%). Fourteen replies (24.1%) moved the search-relative spread across zero. These counts motivate a larger preregistered audit, but five games do not justify fitting a reply-probability model or setting a general risk penalty. The events do provide live, aligned outcomes for further analysis, unlike the replay traces.

This is a 5-game observational sample; do not interpret its +37.60 spread as a ladder gain. Formal rung 13 promotion remains frozen on EX-182 and requires a separately preregistered significant-win confirm.

## Reproduction

```powershell
python scripts/ex043_macondo_panel.py --experiment-id EX-263 --macondo-opponent macondo-simming --base-seed 20265486 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-263_live_telemetry_20265486_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-263_live_telemetry_20265486.jsonl --overwrite
```

The panel JSON identifies HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this hash does not contain the uncommitted telemetry implementation. Focused verification: `tests/test_match_integrity.py`, **7 passed**, exit 0. No Rust source changed; no full pytest or release build was run for this Python-only, opt-in logger. No commit.
