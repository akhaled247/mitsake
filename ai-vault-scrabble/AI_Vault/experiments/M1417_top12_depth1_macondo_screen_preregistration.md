# M1417 preregistration — wider top-12 depth-1 root support screen vs Macondo go auto

## Question

Does widening the champion's depth-1 static-equity candidate support from 6 to 12 roots (same 4 trials, same depth 1, same legacy utility and reply policy) improve match points against pinned Macondo Zig v1.0.8 SIU `go auto` by reducing candidate omission without the clock and depth confounds of prior depth-2 packages?

## Mechanism and arms

- Control: current champion defaults: Rust depth-1, 6 candidates x 4 trials, `equity` pool, `max_score` reply, legacy utility, exact endgame threshold 6, score guard on, 2,000 ms actor clock, 20 ms reserve, cooperative move generation.
- Candidate: same profile with `--search-candidates 12` (top-12 static-equity plays, 4 trials each). No other option changes. `endgame_aware_eval` and `pre_endgame_aware_eval` remain off in both arms.
- Rationale: M1258 tested uniform trial multiplication (6x64), finding no gain; M1295 tested a coupled 12-root depth-2 budget package with 8 trials and cap/fallback issues; M1415/M1416 tested late-game evaluator terms. A clean top-12 vs top-6 depth-1 comparison at the same clock and opponent is not yet established on current Macondo.

## Conditions and cohort

- Opponent: local pinned Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, local data/model, four workers each side, 2,000 ms per-decision actor clock, 20 ms reserve, cooperative move generation.
- Fresh cohort: smoke seed `20303483` (one seat-swapped cluster, two games per arm, blind integrity only); main block `20303463-20303482` (20 fresh NWL23/WESPA clusters, two seat-swapped games per arm; 40 games/arm, 80 total). Seeds reserved before run; main row marked `INVOKED_RETIRED` before first arm and `CONSUMED` only after both arms, both audits and paired summary.

## Clock policy and audits

Both engines request 2,000 ms per decision; audit ceiling is prospectively 2,100 ms (5% transport/scheduler tolerance used in M1416). Report raw maxima and counts above 2,000/2,050/2,100 ms for each actor. Both arms must pass independent outcome-excluding legality, deal and clock audits before any outcome analysis. Candidate search work/time is reported; any cap or fallback gate failure is recorded.

## Analysis and screen gate

Primary is paired seed-cluster match points (win=1, draw=0.5, loss=0), candidate minus control over the 20 seat-swapped clusters. Supporting: W/D/L, mean paired spread delta, game-total decision walls, per-decision timing. Use 20,000 paired-cluster bootstrap resamples with seeds `14170101` (MP) and `14170102` (spread). Advance to an independent fresh-seed confirmation only if both audits pass, candidate-minus-control mean paired MP delta is at least +0.02, and mean paired spread delta is positive. No champion default change follows from this screen.

## Integrity and limits

Source, native extension, lexicon, local assets and preregistration are frozen before smoke. No outcomes are read before both arms complete and audits pass. Twenty clusters give a wide interval; a null result will not prove equivalence. No seed reuse, no post-result criterion changes, and no restricted-data transfer.
