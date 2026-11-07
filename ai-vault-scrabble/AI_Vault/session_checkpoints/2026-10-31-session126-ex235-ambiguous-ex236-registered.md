# Session 126 checkpoint — EX-235 ambiguous, EX-236 registered

Date: 2026-10-31
Initiative: `NWL23-MACONDO-ELITE`
Formal head: rung 13 `macondo-simming`, still **BLOCKED**.

## EX-235 disposition

Bound-aware endgame TT was correct against reference minimax but did not clear rung 13. Screen: **−23.2** (95% CI **−53.23..+6.83**), score rate .20. Confirm: **−6.2** (95% CI **−51.50..+39.10**), score rate .40 (8–12), **ambiguous**. Hasty guardrail: **+14.4** (95% CI **−34.26..+63.06**), score rate .60 (3–2). Exact solver ran five times in the confirm (45,661 nodes / 1.557 s total), limiting panel exposure.

All screen, confirm, and guardrail timelines are complete (120, 469, and 118 turns). Confirm JSONL was reconstructed after a duplicate replay process truncated the earlier entries; final JSONL validates 20 complete game indices and 469 unique turn records. The panel JSON remained authoritative. Full evidence: [`EX-235_bound_aware_endgame_tt_results.md`](../experiments/EX-235_bound_aware_endgame_tt_results.md).

Pre-change pytest: 442 passed, 1 skipped. Rust: 17/17. Focused endgame/oracle: 7/7. Release maturin build succeeded. Post-change pytest: 444 passed, 1 skipped in 385.01s. No floors changed.

## Next mechanism

EX-236 is registered and preregistered: per-solve chess history-heuristic ordering in exact endgame alpha-beta. Survey: [`M-245_chess_history_heuristic_survey.md`](../experiments/M-245_chess_history_heuristic_survey.md). Preregistration: [`EX-236_history_ordered_endgame_preregistration.md`](../experiments/EX-236_history_ordered_endgame_preregistration.md). Seeds: screen/confirm `20264281`–`20264300`, hasty guardrail `20264301`–`20264305`.

Next operation is EX-236's pre-change full pytest gate from `mitsake/` using `ai-vault-scrabble/.venv`. Do not run a Macondo panel concurrently. Then implement/test the single history-order intervention and return through the required gates.

Working tree remains dirty with earlier experiment/code artifacts and EX-235 changes; do not revert or commit. Panel JSON git revision is `24f491e0f00b1419b2217c6eb2da1fdd974bd466` and does not include the dirty implementation.
