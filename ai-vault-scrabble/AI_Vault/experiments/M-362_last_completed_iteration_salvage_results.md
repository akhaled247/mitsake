# M-362: retain the last completed PEG1 iteration — results

## Disposition

The preregistered development-set gates passed. At the same 250ms search deadline per candidate, returning the last fully completed iteration increased usable values from M-361's 72/97 (74.2%, depth-3 only) to 96/97 (99.0%): 72 depth-3 values, 24 depth-2 values, and one candidate with no completed iteration. All 97 candidates were legal; all 12 recomputed exact root values matched M-360.

Across all 12 positions, PEG1 with salvage selected actions with mean exact regret 0.42, versus 2.50 for immediate-score ranking. On the nine positions evaluable under both the M-361 control and M-362 salvage, both PEG1 variants selected the same move in every position (mean regret 0.56); the salvage method made an additional decision available in three previously unevaluable states. Among the four positive-regret positions, PEG1 ranked exact-best above the observed move in 3/4; immediate score did so in 3/4 as well. There is no pairwise-ranking improvement over score in this tiny set.

This is a promising availability/decision-quality mechanism signal on reused development positions, not independent confirmation or general strength evidence. The exact-best action was appended to the diagnostic candidate set when absent from the top eight, so the result does not establish root candidate-generation quality. Do not wire the variant into production yet.

## Interpretation

The mechanism did what was hypothesized: it preserved fully completed depth-2 values instead of discarding them after a deeper timeout. Completion increased by 24 actions and made all but one candidate usable. The treatment did not consume more search time by design; mean action wrapper time was 93.7ms, median 31.5ms, p90 250.2ms (the wrapper timing includes state cloning/action application around a 250ms search deadline).

Regret gains are concentrated in one previously unevaluable seven-tile state: M-361 had no PEG1 selection there; M-362 selected a zero-regret move while the immediate-score choice had 19 points of exact regret. Across the nine common-evaluable positions the treatment did not change the move selected. This supports the fallback's usefulness as a failure recovery path, but does not show a broader policy advantage.

## Correctness and artifacts

- Targeted Rust test `bounded_peg_diagnostic_returns_only_a_completed_action_value`: passed with both ordinary and salvage modes; both match at full depth.
- Release native extension built successfully and exposed the diagnostic-only flag. No agent caller or defaults changed.
- 12/12 exact root values matched the frozen M-360 oracle; 97/97 candidate actions matched legal native actions.
- No new seeds or competitive panels were used.
- Canonical raw data: [`M-362_last_completed_iteration_salvage.json`](M-362_last_completed_iteration_salvage.json), input hash and script hash frozen within.
- Control: [`M-361_bounded_endgame_continuation.json`](M-361_bounded_endgame_continuation.json).
- Implementation: `mitsake/scrabble_native/src/endgame.rs`, `mitsake/scrabble_native/src/lib.rs`; evaluator: `mitsake/scripts/m362_last_completed_iteration_salvage.py`.

## Next

Register a fresh, privacy-bounded observation cohort and look for independent empty-bag positions with 7–8 combined rack tiles. Recompute exact oracle values and test the last-completed fallback on that disjoint position set before considering any PEG1 routing or strength panel. Preserve the current champion, EX-182 court, and exact threshold.

## Reproduction

From `mitsake/` (using the connected research virtual environment):

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m362_last_completed_iteration_salvage.py --m360-json ..\ai-vault-scrabble\AI_Vault\experiments\M-360_pooled_empty_bag_exact_oracle_audit.json --m352-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --trace352 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --trace357 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-362_last_completed_iteration_salvage.json --wall-cap-seconds 3600
```
