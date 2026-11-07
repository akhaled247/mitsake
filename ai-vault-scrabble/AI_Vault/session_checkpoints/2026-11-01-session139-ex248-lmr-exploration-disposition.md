# Session 139 checkpoint: EX-248 LMR exploration disposition

## Outcome

EX-248 tested chess-derived late-move reductions in staged one-bag PEG under the owner-approved post-EX-239 exploration policy. The 5-game treatment screen was +69.0 (95% CI −42.66 to +180.66), not crushed. Its independent 5-game control screen was −22.6 (95% CI −53.20 to +8.00); the unpaired difference was +91.6 (Welch 95% CI −64.33 to +247.53).

Treatment/control exploration confirms ran on fresh independent blocks. Treatment was +9.7 (95% CI −36.56 to +55.96); control was −62.0 (95% CI −122.80 to −1.20). The unpaired difference was +71.7 (Welch 95% CI −10.61 to +154.01). Treatment confirmation had no eligible one-bag state, so LMR did not activate. Screen diagnostics had two PEG activations, eight of 64 finalist-world evaluations completed, two fallbacks, 2,960 LMR reductions, and zero full-depth re-searches. The screen signal did not establish a gain from LMR.

Hasty guardrail was +49.6 (95% CI −29.35 to +128.55), diagnostic only. All five same-seed timeline traces were written. Rung 13 remains blocked; no promotion claim.

## Quality

Pre-change pytest: 463 passed, 1 skipped. Post-change pytest: 464 passed, 1 skipped. Focused tests: 36 passed. Rust release tests: 29 passed. Release extension build succeeded. No quality floor changed.

## Artifacts and routing

- Results: [`EX-248_lmr_peg_results.md`](../experiments/EX-248_lmr_peg_results.md)
- Preregistration: [`EX-248_lmr_peg_preregistration.md`](../experiments/EX-248_lmr_peg_preregistration.md), including Amendment 1 documenting independent seed arms
- Survey: [`M-263_chess_late_move_reductions_survey.md`](../experiments/M-263_chess_late_move_reductions_survey.md)
- All treatment/control/guardrail seeds `20264701`–`20264735` consumed
- Next: M-264 survey/preregister a distinct search mechanism on fresh seeds above `20264735`
- Panel revision: HEAD `24f491e`; dirty worktree, no commit
