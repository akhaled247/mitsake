# Neural Reset M0 Report (2026-12-31)

**Stage:** M0 per whitepaper §8, under preregistration
`NEURAL_RESET_M0_PREREG_2026-12-31.md` (pilot arms, CRN-lite coupling,
clocks, predicted budget). Owner approvals recorded: all M stages approved;
Track A local NWL23/KLV2 approved (no public redistribution); Track B
conditional on ENABLE1 license verification + Macondo ENABLE1 smoke test
(still open, §4). Artifacts: `M0_PILOT.json`, `M0_PROBES.json`,
`M1_THROUGHPUT.json`, `M1_THROUGHPUT2.json`, `M1_MOVEGEN.json`; tools
`tools/m0_pilot.py`, `tools/m0_probes.py`, `tools/m1_*.py`.

## 1. Rust core parity / clocks / edge cases

- Targeted Python parity subsets on the built extension (NWL23):
  endgame/clock/deadline selections across test_agents, test_depth2_rollout,
  test_counter_search: **10 passed**; ismcts toy + best-play suites:
  **11 passed**. Zero failures.
- Pre-existing environment failure (not M0-caused): 15 test files fail
  collection because `psutil` is absent from the venv
  (documented historical environment failures, TASK.md §2); they are
  unrelated profile/diagnostic modules. M0 does not depend on them.
- Rust unit tests in ismcts.rs (2), mccfr.rs (3), bag_empty_id_exact.rs
  (10), endgame.rs (41) were inventoried in M-1 but not re-run under M0
  (no cargo rebuild performed; parity evidence is via the Python suites
  above against the shipped extension). Flagged for Critic: if a cargo
  re-run is required for the M0 gate, it is a bounded follow-up (~one
  build), not a blocker to the measurements below.
- Exact-endgame edge cases (M-1 §3 carried forward): playout and
  six-zero settlement with rack penalties in game.rs, explicit
  Interrupted status in bag_empty_id_exact, pass fallback on ties in
  fast_endgame. NWL23-only parity per preregistration.

## 2. Throughput / latency / memory (this host, 8840HS)

| Measurement | Result | Source |
|---|---|---|
| native_list_plays (movegen+conversion wrapper) | 871.5 moves/pos, 12.6 ms mean (p50 6.9), ≈69,110 legal moves/s | M1_MOVEGEN.json |
| native_list_plays_gaddag | 23.4 ms mean (p50 4.8; one 851 ms outlier), ≈37,316 moves/s | M1_MOVEGEN.json |
| rank candidates=6 / =50 | 6.02 ms / 5.45 ms mean | M1_THROUGHPUT.json |
| native_best_play | 2.52 ms mean | M1_THROUGHPUT.json |
| champion depth-1 choose (5 s court) | 63.5 ms mean, p95 162 ms | M1_THROUGHPUT.json |
| champion depth-2 choose (1 s pilot config subset) | 647–766 ms mean | M1_THROUGHPUT.json / M1_THROUGHPUT2.json |
| depth-2 simulations/s (SearchStats.simulations) | ≈165/s mean (range 55–488) | M1_THROUGHPUT2.json |
| peak RSS (measurement process) | 364 MB (PeakWorkingSet64) | M1_THROUGHPUT2.json |
| thread scaling | rank50: RAYON=1 8.30 ms vs default 8.08 ms; depth-1 choose: 62.5 vs 65.6 ms — no per-call scaling; parallelism is process-level (panels) | M1_THROUGHPUT2.json, M0_PROBES.json |

Caveats carried from M-1: rank-call returned-moves/s is a proxy (full
legal set generated+scored internally); the movegen wrapper includes
Python Move conversion (unseparated). K=1 rank latency (7.05 ms mean)
confirms generation+scoring dominates.

## 3. H2H pilot SD (100 clusters, preregistered)

Arms: A = champion depth-1 court; B = depth-2/candidates=12/trials=8;
1 s deadline/100 ms reserve both arms; seat-swapped pairs from common
`Game.new(seed)` deals (CRN-lite, disclosed in preregistration);
seeds `1875000001-1875000100` fresh local NWL23.

- Valid: **100/100 clusters** (200 games, 4,781 decisions), max deadline
  overrun **0.0 ms**.
- Paired (B−A) spread: mean +10.83, **SD 56.35**.
- Paired (B−A) MP: mean +0.15, **SD 0.661** — materially *above* the
  Macondo-anchor SD (~0.42). H2H MP variance is not smaller; the
  whitepaper §7.1 warning ("anchor SDs are not assumed valid for H2H")
  is confirmed in the adverse direction for MP.
- Cost: serial wall sum 1,611.6 CPU-s (≈0.45 core-hours) for 200 games
  ≈8.1 CPU-s/game at the 1 s mixed-arm clock; elapsed wall 217 s on
  8 workers. **Within the signed cap (4 core-hours / 45 wall-minutes).**
- The B−A means are pilot descriptives only (no efficacy claim; B is a
  heavier classical config by construction).

Recomputed sizing from pilot SDs (n = (2.80·SD/δ)²):

| Target | Clusters needed (pilot SD) | Anchor-based (whitepaper §7.2) |
|---|---:|---:|
| Spread +10 (internal primary) | **249** | 477 |
| MP +0.03 (H2H) | **≈3,810** | 1,540 |
| MP +0.05 (H2H) | ≈1,370 | 550 |

## 4. Feature-cache probe (Sec. 5 call site)

`post_reply_features` (13 features incl. KLV2 leave_value +
native_max_play_score) over 200 start-of-turn states: **mean 3.93 ms,
p50 2.46 ms, p95 11.1 ms**. Against the M2 target (≤5–10 µs mean per
candidate evaluation) the Python path is **~400–800× too slow** and
cannot be called per candidate at search leaves. M1/M2 design
requirement (carried as an M0 finding, not a blocker): features must be
computed in Rust and/or cached per (board, rack) with incremental
updates; the probe quantifies the gap. Leakage surface re-verified:
public board/scores/history + own rack only (M0_PROBES.json).

## 5. Core-hour model and signed budget recommendation

Measured anchors for budgeting: movegen wrapper ~69k moves/s;
depth-1 choose ~63 ms; depth-2 choose ~0.65–0.77 s at pilot budgets;
depth-2 sims ~165/s; H2H game (both arms, 1 s clock) ~8 CPU-s.
Whitepaper caps remain the authority (M1 labels ≤48 core-hours; M1+M2
≤96 core-hours). M0 actual spend: pilot 0.45 core-hours + probes/audits
<0.2 core-hours. Recommended M1 budget (for Critic/owner sign-off in the
M1 preregistration): self-play 20k games at depth-1 court ≈20,000 ×
~4 CPU-s ≈22 core-hours — inside the 48 core-hour label cap only if
label generation (50k×K16×W8 rollouts) is measured separately and kept
lean; otherwise reduce games before exceeding caps. No external compute.

## 6. Gate assessment

- Parity/clock/edge-case tests: PASS on targeted subsets (10 + 11 tests,
  zero failures; 15 pre-existing psutil collection errors unrelated).
- Throughput/core-hour model: measured (above), pilot within cap.
- Signed budget: this report + preregistration caps; M1 budget to be
  signed in its preregistration with Critic agreement.
- Open items carried (not M0 blockers): cargo unit-test re-run if Critic
  requires it; Track B ENABLE1 license verification + Macondo ENABLE1
  smoke test (owner decision 2026-12-31: conditional); NWL23-in-git
  release posture (Track A approved for local use, no redistribution).

**M0 gate: ready for Critic review.** No M1 data generation started.
