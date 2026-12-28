# Early/midgame rack-board trajectory residual reranker: 40-cluster Matched-5s Macondo development gate

**Stage:** mechanism development / exploration. Fresh local nonofficial seeds
only; no official seeds, default change, promotion, or strength claim. Closed
for external advancement after predeclared gate failure.

## Mechanism

Default-off depth-1 reranker on the existing top-6 equity shortlist at
`bag_count >= 20` (`--search-early-rack-board-trajectory-residual`, min bag 20,
4 paired public worlds):

1. For each of 4 deterministic sampled public worlds (uniform opponent rack +
   shuffled residual bag), apply each shortlisted candidate play.
2. Simulate the unchanged max-score opponent reply on that board using the
   sampled opponent rack, and refill our rack from the residual bag.
3. Compute our best next-turn static-equity play (score + KLV leave) on the
   surviving post-reply board with our refilled rack; subtract the pre-refill
   rack-only leave already priced by the depth-1 baseline so the leave term is
   not double counted; add the residual to the legacy candidate value.
4. Preserve the score-sacrifice guard and exact-endgame dispatch; deadline
   guard aborts to normal sampled search if remaining budget is below 80 ms.

The method differs from a depth-2 static-equity lookahead in retaining the
unchanged max-score opponent reply model and scoring next-turn board fit with
an explicit residual over the existing baseline leave; it still overlaps the
depth-2 trajectory family and behaved similarly.

Validation: focused tests (`tests/test_rust_early_rack_board_trajectory.py`)
cover default-off, validation, below-window inactivity, activation,
determinism, no deadline overrun, and clock-abort fallback. Related suites
passed (`test_rust_early_rack_board_trajectory.py`, `test_agents.py`,
`test_bench_external.py`: 51 passed).

## Predeclared 40-cluster matched-5s gate

Fresh local nonofficial seeds `993000001–993000040` (40 paired seat-swap
clusters = 80 games per arm), five chunks of 8 clusters, matched **5,000 ms
decision deadline** and **5,000 ms SIU movetime** against pinned Macondo Zig
v1.0.8 (`macondo-tf` SIU). All arm tasks completed in 392.9–446.0 s (under
600 s). Gate: ΔMP >= +0.02 with 95% CI lower >0, Δspread >=0, >=10% changed
eligible turns vs same-prefix base, clocks clean.

| Metric | Control | Candidate | Paired delta (95% CI) |
|---|---:|---:|---|
| Match points | 0.3875 | 0.3375 | **-0.0500** `[-0.1875, +0.0875]` |
| Mean spread | -20.30 | -26.36 | **-6.0625** `[-29.7375, +16.4875]` |
| Search ms / pair | 1,788.7 | 4,665.2 | — |
| Game wall s / 80 games | 2,094.1 | 2,132.2 | — |

- Cluster SD of ΔMP: **0.4356**; SE **0.0689**; approximate 80%-power MDE
  (2.8·SE) **0.193 MP** — 40 clusters can screen large gains but cannot
  resolve +2 pp reliably.
- Clock/integrity: **0.0 ms max deadline overrun**, 0 aborts; all 160 games
  completed.
- Activation/coverage: candidate trajectory evaluator active on **615/928**
  candidate Search decisions (**66.3%**; bag>=20 window), 2,460 sampled worlds,
  3,690 candidate evaluations; 225 score-guard overrides; 138 selections were
  not static-equity top.
- Same-prefix action change: **69/233 = 29.6%** changed eligible Search turns
  across 80 paired games (75/80 games had a same-prefix divergence; prefix
  comparison stops at first divergence).
- Gate result: **FAILED** (ΔMP below +0.02, CI lower <0, spread mean <0 despite
  >10% changed turns and clean clocks).

## Disposition

The early/midgame rack-board trajectory residual reranker produced high
activation and substantial same-prefix action change but was **negative** on
the predeclared 40-cluster Macondo gate (`-0.050 MP`, CI crosses zero; spread
point negative). The route is **CLOSED for external advancement**; code and
diagnostics remain opt-in/default off. No official seeds, default change,
promotion, or official confirmation were used. This result also reinforces
that next-turn board-fit residual alone does not beat the KLV/additive leave
baseline in full games.

## Artifacts

- `mitsake/scrabble_engine/agents.py`
- `mitsake/scrabble_engine/macondo_match.py`
- `mitsake/scrabble_engine/search_stats.py`
- `mitsake/scrabble_engine/search_diagnostics.py`
- `mitsake/scripts/ex043_macondo_panel.py`
- `mitsake/scripts/run_bench_external.py`
- `mitsake/tests/test_rust_early_rack_board_trajectory.py`
- `docs/research/tools/early_rack_board_panel_dev.py`
- `docs/research/tools/early_rack_board_prefix_compare.py`
- `docs/research/discovery/EARLY_RACK_BOARD_TRAJECTORY_40_2026-12-28.json`
- `docs/research/discovery/EARLY_RACK_BOARD_PREFIX_COMPARISON_2026-12-28.json`
