# M1153 output field correction

The runner stored the pre-play `view.board` in a field named `post_board`; that label was inaccurate. The per-record `post_board_hash` was calculated from the actual board after applying the recorded play. During closeout, the misleading unused `post_board` field was removed from `M1153_refill_opportunity_results.json`. The original result file is preserved as `M1153_refill_opportunity_results_precleanup.json`. No numerical results, actions, sampled worlds, or analysis rows changed.
