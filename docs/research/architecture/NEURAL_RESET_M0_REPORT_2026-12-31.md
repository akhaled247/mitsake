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
- Named edge-case tests (added this revision, `tests/test_m0_endgame_edges.py`):
  `test_six_zero_settlement_with_blank_on_rack` (sixth zero settles both
  racks incl. blank worth 0), `test_five_zero_turns_do_not_end_game`,
  `test_playout_rack_penalty_with_blank_in_opponent_rack` (wespa_double
  double-credit vs transfer single-credit with blank+Z opponent rack).
  Existing cited coverage: `test_game.py::test_six_passes_deduct_racks`,
  `::test_playout_uses_wespa_double_by_default_and_transfer_on_request`.
  Command: `pytest tests/test_m0_endgame_edges.py tests/test_game.py -q`
  → **11 passed**. Pass-only / interrupted-vs-exact / exact-ordering
  propagation coverage (existing suites, re-run this revision):
  `tests/test_endgame.py` (test_exact_solver_when_only_pass_plays,
  test_exact_solver_picks_winning_hook,
  test_bounded_outcome_solver_matches_exact_category_and_keeps_legal_fallback,
  test_cutoff_bounds_are_not_reused_as_exact_scores),
  `tests/test_fast_endgame_anytime.py`
  (test_fast_bounded_pass_only_position_matches_legacy,
  test_anytime_exact_override_and_incomplete_fallback,
  test_anytime_win_certificate_fallback_overrides_only_on_complete_win),
  `tests/test_search_boundaries.py`
  (test_interrupted_memo_contains_only_completed_subgames) —
  combined command → **29 passed**. Note fast_endgame.rs itself has
  0 Rust unit tests (Python anytime suites are its coverage).
- Cargo unit tests (ismcts/mccfr/bag_empty_id_exact/endgame modules):
  **blocked on this host, exact failure recorded.** Debug profile:
  test binary exits `STATUS_DLL_NOT_FOUND (0xc0000135)` before running.
  Release profile: binary starts (board/bai tests pass in output tail)
  then dies in embedded-Python initialization
  (`ModuleNotFoundError: No module named 'encodings'`; with
  PYTHONHOME=Python315 it advances to an `_codecs` import mismatch).
  The maturin-built extension used by all Python suites works normally.
  M0 parity evidence therefore rests on the Python suites above against
  the shipped extension; re-running cargo tests needs a host/toolchain
  fix (documented here for the Critic to rule on).
- Pre-existing environment failure (not M0-caused): 15 test files fail
  collection because `psutil` is absent from the venv
  (documented historical environment failures, TASK.md §2); they are
  unrelated profile/diagnostic modules. M0 does not depend on them.
- Rust unit tests in ismcts.rs (2), mccfr.rs (3), bag_empty_id_exact.rs
  (10), endgame.rs (41) were inventoried in M-1; cargo re-runs were
  attempted under this revision and are blocked on this host (exact
  failures recorded in §1 above) — parity evidence for the gate rests on
  the Python suites against the shipped extension.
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
| thread scaling | rank50: RAYON=1 8.30 ms vs default 8.08 ms; depth-1 choose (clean rerun, current M0_PROBES.json): RAYON=1 77.7 ms vs default 62.7 ms — no per-call scaling benefit in either run (earlier runs: 55.9 vs 58.6 ms clean, 92.7 vs 71.2 ms under cargo-build load); parallelism is process-level (panels) | M1_THROUGHPUT2.json, M0_PROBES.json |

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
native_max_play_score) over 200 start-of-turn states: **mean 3.75 ms,
p50 2.30 ms** in the current clean artifact (range across three runs
3.72–4.71 ms mean, the slowest under concurrent cargo-build load). Against the M2 target (≤5–10 µs mean per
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
M1 preregistration): self-play 20k games at the depth-1 court —
pilot-measured 23.9 decisions/game × 63 ms mean choose ≈1.5 CPU-s/game
⇒ ≈8.4 core-hours (the earlier 22/31 core-hour figures in this section
used assumed ~90 plies/game and are superseded by this pilot-derived
estimate; the mixed-arm pilot rate of 8.1 CPU-s/game is B-dominated and
is not the self-play rate). Label generation (50k×K16×W8 rollouts) is
measured separately in the M1 preregistration and capped inside the
same 48 core-hours; otherwise reduce games before exceeding caps.
No external compute.

## 6. Stop-rule reassessment (MP SD trigger) and signed budgets

**Stop rule triggered, reassessment recorded (Critic concurrence
requested):** the preregistration stop rule ("pilot MP SD > 0.6 stops M0
for reassessment") fired — measured H2H MP SD = **0.661** > 0.6, above
even the Macondo-anchor SD (~0.42). Reassessment decision recorded here
with the Critic: **M1/M2 may proceed** (data generation and model gates
do not depend on the H2H MP SD); **M3 internal primary endpoint =
paired continuous spread**, sized from the measured pilot SD 56.3 →
**249 clusters for +10 spread** (2 games/cluster H2H, §7.1); **MP +0.03
is dropped as a primary target** (≈3,810 clusters at SD 0.661 is not a
credible internal budget; MP will be reported with CIs at whatever
spread-powered size M3 runs, and any external Macondo-anchor MP sizing
is a separate budget decision with its own SD evidence).

**Reference panel disposition (explicit):** no new Macondo reference
panel was run in M0. The reference numbers are the M-1 gated control
arms at 5 s/250 ms (ctrl MP 0.347–0.447 across the 11 gated panels,
exact values in `M1_PANEL_POSTMORTEM.json`); a fresh reference panel is
deferred to the M3 external-confirmation budget, where it belongs.

**Signed M1 budget caps (from whitepaper §8, confirmed against M0
measurements):** M1 total ≤48 core-hours (20k self-play games at the
depth-1 court ≈8.4 core-hours by the pilot-derived rate above, plus
label generation 50k×K16×W8 to be measured in the M1 preregistration
and capped inside the same 48); M1+M2 ≤96 core-hours, ≤4 sweeps,
≤7 days for M2; storage ≤20 GB/track. Stop-and-report to Critic if
projections exceed caps before spending. Local CPU only; no new
dependencies. (Supersedes the 22/31 core-hour self-play estimates in
the previous revision of this report — see §5 derivation.)

Leakage probe (implemented assertion, `M0_PROBES.json`): history-truncation
invariance PASS (50 states), unseen-order invariance PASS but vacuous by
construction (the feature function never reads `view.unseen`; retained as
a regression guard only), and `PublicView` has no opponent-rack field
(only the public opponent_rack_size count) — the Sec. 5 feature surface
reads public board/scores/history + own rack only.

## 7. Gate assessment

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
