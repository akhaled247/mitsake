# Neural Reset M0 Preregistration (2026-12-31)

**Authority:** owner approval of all M stages (MSG-20261231T043621Z-90acef)
after Critic PASS on revised M-1 (b37667f4). Whitepaper §8 M0 row:
"Reuse/verify Rust core; measure legal moves/s, 2-ply sims/s, latency,
memory, 1/N threads; 50–100 cluster H2H pilot SD; reference panel;
feature-cache latency; exact-endgame audit." Gate: parity/clock/edge-case
tests pass; measured throughput/core-hour model; signed budget; no Phase 2.

## Arms and coupling (pilot)

Internal head-to-head only (SD measurement, no efficacy claim):

- **Arm A (classical baseline):** champion depth-1 court —
  SearchAgent(candidates=6, trials=4, rollout_depth=1, max_score reply,
  legacy utility, equity pool, exact endgame ≤6, score-sacrifice guard),
  1000 ms total decision deadline, 100 ms reserve, cooperative movegen.
- **Arm B (deeper classical):** identical court with rollout_depth=2,
  candidates=12, trials=8. B exists to make the pilot a real A/B pairing
  for SD purposes; no superiority hypothesis is tested at M0.
- **Cluster:** one seed, 2 games (A/B seat-swapped). CRN/bag coupling:
  both games in a cluster start from `Game.new(seed)` (identical initial
  racks and bag order); draw streams diverge after differing plays —
  documented CRN-lite for internal SD measurement (Macondo panels'
  preserved-rack coupling is stronger and remains the external standard).
- **Pilot size:** 100 clusters (200 games), fresh local seeds
  `1875000001-1875000100`, NWL23 only. Metrics: per-cluster paired spread
  and MP deltas (B−A), cluster SDs, per-decision wall/CPU time, deadline
  overruns. No efficacy gate; output is SD + cost model for M3 sizing.

## Predicted budget (signed cap)

From M-1 throughput (depth-1 choose mean 63 ms, depth-2 choose mean
~650–770 ms at the M0 B config family, movegen ~69k moves/s wrapper):
per game ≈90 plies × mean(A,B) ≈ 90 × 0.36 s ≈ 32 CPU-s ⇒ 200 games
≈6,400 CPU-s ≈ **1.8 core-hours**, wall ≈15–30 min on 8 workers.
**Cap: 4 core-hours / 45 wall-minutes.** If the pilot exceeds the cap,
stop, report partial clusters with reason, and re-budget before resuming.
No external compute, no new dependencies, NWL23 local only.

## Measurements (this preregistration)

1. Native parity/clock: targeted pytest subsets (test_agents endgame/
   clock selections, test_depth2_rollout) + Rust unit tests for
   ismcts/mccfr/endgame modules via cargo if build is cached (else Python
   parity tests only, disclosed).
2. Throughput extension (tools/m1_throughput2.py lineage):
   - legal moves/s and movegen latency via `native_list_plays` /
     `native_list_plays_gaddag` (wrapper includes Python Move conversion;
     separation caveat carried from M-1);
   - 2-ply simulations/s from SearchStats.simulations on depth-2 chooses;
   - search-path thread scaling: depth-1 choose latency at
     RAYON_NUM_THREADS=1 vs default (subprocesses);
   - peak RSS (PeakWorkingSet64).
3. Feature-cache probe (Sec. 5 call site): latency of
   `post_reply_features` (13-feature, incl. leave_value + max-play) over
   200 post-reply states, mean/p50/p95; explicit M2 target ≤5–10 µs mean
   per candidate evaluation is *not* expected to be met by the Python
   feature path — the probe quantifies the gap and the cache design
   requirement. Leakage check: features read only public board/scores/
   history + own rack (code inspection + assertion in probe).
4. Exact-endgame parity (NWL23 only): targeted tests for pass-out
   endings, six-zero settlement with blanks on racks, rack-penalty
   tie-breaks, interrupted-vs-exact status propagation.

## Stop rules

Any parity/clock failure, pilot cost > cap, or SD materially above the
Macondo-anchor range (MP SD >0.6 or spread SD >120) stops M0 for
reassessment with Critic before M1. No training-data generation (M1)
starts until M0 report + Critic PASS.
