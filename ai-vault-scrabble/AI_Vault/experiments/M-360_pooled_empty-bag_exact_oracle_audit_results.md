# M-360: Pooled empty-bag exact-oracle audit — results

## Disposition

**The narrow pre-endgame gap recurred, but naive threshold expansion is computationally impractical.** Across 12 empty-bag states from M-352 and fresh M-357 (five and seven respectively), exact minimax found zero score regret in all five states with at most six combined rack tiles. At seven/eight tiles, four of seven selected moves were 10–15 points below exact value; three had zero regret.

These are only 12 states and do not establish a strength gain. The gap motivates research into bounded/selective exact endgame computation. It does not authorize changing the production threshold, which remains six. EX-221's threshold-10 intervention remains rejected.

## Cost and integrity

- 12/12 preregistered states completed; exact empty-bag opponent-rack reconstruction and selected-move validation passed.
- Exact monotonicity violations: 0. Threshold-six value disagreements: 0/5. Exact best-move identity agreed with the baseline selected move in 6/12 states.
- Seven/eight-tile solves averaged 16.4s (7 tiles) and 23.4s (8 tiles), with worst solve 46.4s. The 7-tile worst case used 1.66M nodes. Overall diagnostic runtime was 140.8s.
- Exposure/value-delta Spearman was -0.256 over 12 positions; too small and descriptive only.
- No seeds, strength panels, or production defaults changed.

## Interpretation

There is a real narrow opportunity: three of four seven-tile positions and one of three eight-tile positions had positive exact value gaps, while all five positions inside the current threshold agreed with exact value. But full exact solving at 7–8 tiles costs seconds to tens of seconds and has a long tail. A useful follow-up must bound work and provide a graceful fallback. Do not simply retest threshold 10 or reuse the exact solver without a budget.

## Next experiment

M-361 should profile a default-off, node-budgeted exact endgame continuation for empty-bag states with 7–8 combined tiles. Compare frozen node budgets on these same 12 diagnostic states, recording move regret against the exact oracle, completed states, decision time, and fallback rate. No strength panel until correctness, node-bound enforcement, and compute cost are verified; no exact-threshold default change.

## Reproduction

From `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m360_pooled_empty_bag_exact_oracle_audit.py --m352-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --trace352 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --trace357 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-360_pooled_empty_bag_exact_oracle_audit.json --wall-cap-seconds 1200
```

Per-state values, node counts, timings, and source hashes are in [`M-360_pooled_empty_bag_exact_oracle_audit.json`](M-360_pooled_empty_bag_exact_oracle_audit.json); preregistration: [`M-360 preregistration`](M-360_pooled_empty-bag_exact_oracle_audit_preregistration.md).
