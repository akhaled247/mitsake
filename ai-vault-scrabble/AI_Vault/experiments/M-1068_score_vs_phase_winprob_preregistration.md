# M1068 preregistration: score vs phase-conditioned win-probability policy

## Question and frozen positions
Use six close-score public M1062 views in `M-1068_close_score_winprob_freeze.json`: loss and non-loss control in early bag>=42, mid bag14-41, and late bag1-13. They are distinct decisions from M1066's exact cohort. The source traces contain only acting public rack/board/scores/bag and combined unseen multiset.

## Policies and activation
Compare existing `depth2_objective=spread` with existing `depth2_objective=win_prob` using the same E4+S8 budget96 root pool, 12 roots, 8 requested trials, native Rust, max-score reply, 1200 ms cap, deterministic paired search seeds. `win_prob` maps projected margin to a normal-CDF probability using public unseen-tile count (phase) and fixed tempo; do not retune it. Do not use `empirical_win_prob`: prior EX-275/276 and M1019 duplicate/integrity stop prohibit reopening that same mechanism. First record root admission, candidate values, activation/range/saturation, action agreement, cap/fallback, and wall.

## Held-out terminal outcomes and calibration
After both policy actions are frozen, evaluate unique selected actions in 64 independent hidden worlds per position. Within each position/world, both actions get exactly the same sampled opponent rack and bag order; subsequent plays use the same deterministic GreedyAgent continuation for both seats. Record terminal W/D/L and final spread. Search sampling and terminal-world seeds are disjoint. Report paired W/D-point differences and paired bootstrap intervals, but state that Greedy continuation limits competitive interpretation. For win-prob forecasts, score decisive terminal outcomes only for binary Brier/calibration summaries; draws are separate. Do not infer calibration from six positions; show per-position outcomes and reliability coarse bins only.

No default change or games. A targeted opt-in is considered only if activation is real, forecasts are non-saturated and directionally calibrated in close positions, paired terminal W/D improves without a clear phase regression, and cap/work remain within the frozen budget. M1038 and all seed dispositions remain untouched.
