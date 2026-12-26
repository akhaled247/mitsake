# M1418 preregistration — independent confirmation of top-12 depth-1 root support vs Macondo go auto

## Question and basis

M1417's 20-cluster screen found top-12 x 4-trial depth-1 candidate 17-0-23 vs champion 14-0-26, paired MP delta +0.075 (95% CI [-0.125,+0.250]) and spread delta +9.125 ([-33.425,+50.250]), passing its screen gate. This is a fresh independent confirmation on a larger cohort and fresh seed block; no M1417 seeds or outcomes are reused.

## Arms and conditions

- Control: champion defaults (Rust depth-1, 6 candidates x 4 trials, equity pool, max_score reply, legacy utility, exact endgame threshold 6, score guard on, 2,000 ms actor clock, 20 ms reserve, cooperative move generation, four workers each side).
- Candidate: identical except `--search-candidates 12` (top-12 static-equity plays, 4 trials each). No evaluator, search or clock change; late-game flags off.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, local data/model.
- Smoke seed `20303544` (one seat-swapped cluster, two games per arm, blind integrity only).
- Main block `20303484-20303543`: 60 fresh NWL23/WESPA clusters, two seat-swapped games per arm (120 games/arm, 240 total). Seeds reserved before run; main row marked `INVOKED_RETIRED` before first arm and `CONSUMED` only after both arms, both audits and paired summary succeed.

## Clock policy and audits

Both arms request 2,000 ms per decision; prospective audit ceiling is 2,100 ms (same 5% transport/scheduler tolerance as M1416/M1417). Report raw maxima and counts above 2,000/2,050/2,100 ms. Both arms must pass independent outcome-excluding legality, deal and clock audits before outcome analysis. SearchAgent game-total and per-decision time, Macondo game-total time, and any cap/fallback behavior are reported.

## Confirmation gate and analysis

Primary: paired seed-cluster match points (win=1, draw=0.5, loss=0), candidate minus control across the 60 clusters. Supporting: W/D/L, mean paired spread delta, game-total times. Use 20,000 paired-cluster bootstrap resamples with seeds `14180101` (MP) and `14180102` (spread). Confirm only if both audits pass, candidate-minus-control mean paired MP delta is at least +0.03, its 95% bootstrap lower bound is >0, and mean paired spread delta is positive. This confirmation can support a later scoped retention/promotion decision on fresh evidence; it does not by itself change champion defaults.

## Integrity and limits

Source, native extension, lexicon, local assets and preregistration frozen before smoke. No post-result criterion changes, no seed reuse, no restricted-data transfer. Even if the point estimate is positive but the interval crosses zero, report the uncertainty plainly; do not reinterpret a screen as adoption.
