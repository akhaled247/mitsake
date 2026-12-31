# Neural Reset O0 Deeper-Classical-Search Confirmation — Preregistration (2026-12-31)

**Authority:** options memo O0 (ranked first, Critic PASS on revised memo);
owner approval of all M stages. Hard boundaries unchanged: Option H
Phase 1 halted, no M2b Steps 1–2, no M3, no Phase 2/RL, no old-tree
execution, Track A local NWL23 only, CPU-only, no engine code changes.

## Question

Does the deeper classical configuration from the M0 pilot
(depth-2 search, candidates=12, trials=8) beat the champion depth-1
court head-to-head at a matched 1 s clock, at a powered sample size?
M0 pilot (100 clusters): spread +10.83 (SE ≈5.63, 95% CI ≈[−0.2, +21.9]
— crosses zero), MP +0.15 (SE 0.066, CI ≈[+0.02, +0.28]). This is an
unconfirmed pilot signal requiring a preregistered powered panel, not
an established gain.

## Arms (exact frozen configs)

Identical clock/deadline/reserve and score-sacrifice guard on both arms:
SearchAgent, total_decision_deadline_ms=1000, reserve=100,
cooperative movegen, equity pool, exact endgame ≤6,
reject_score_sacrifice_override=True.

- **A (control):** champion depth-1 court — candidates=6, trials=4,
  rollout_depth=1.
- **B (deeper classical):** identical except rollout_depth=2,
  candidates=12, trials=8. (No allocator flags; uniform allocation.)

Flags/configs only — no engine code changes.

## Design

- **250 clusters × 2 seat-swapped games** (500 games), fresh official
  seed block **20304557–20304806** reserved via the benchmark seed
  ledger under experiment **M1487** (RESERVED_NOT_INVOKED at
  preregistration; transition recorded after the run). One cluster =
  one seed played twice with arms seat-swapped.
- **Coupling (documented):** both games in a cluster start from
  `Game.new(seed)` — identical initial racks and bag order (common
  deal / CRN-lite for internal H2H; draw streams diverge after
  differing plays). This is the M0 pilot coupling, retained for
  comparability; Macondo panels use stronger preserved-rack coupling
  and remain the external standard.
- NWL23 local lexicon only (Track A). No external opponent in O0:
  this is an internal A/B confirmation; external Macondo confirmation
  is a separate later step (below).

## Endpoints and gate (predeclared)

- **Primary:** paired cluster spread delta (B−A), game/cluster
  bootstrap 95% CI (cluster = seed, 20,000 resamples, seed 1881100001).
  **Promotion rule: CI lower bound > 0.**
- **Secondary:** paired MP delta (reported with CI; not gated).
- Sizing: 250 clusters from M0 pilot spread SD 56.3 gives MDE ≈
  2.80·56.3/√250 ≈ **+10.0 spread** at 80% power (two-sided 5% via
  the 2.80 factor). If the pilot misses, sample size is not extended
  post hoc.
- Exclusions: none predeclared beyond invalid clusters (reported with
  reason, retained in counts). Deadline overrun > 1 ms on any decision
  fails the clock gate regardless of outcome.
- Stop rules: cost cap breach (below), overrun gate failure, or any
  crash/invalid cluster rate > 2% → stop and report partials.

## Budget (signed, metered)

- Expected: 500 games × ~8 CPU-s (M0 mixed-arm measured rate) ≈
  **1.1 core-hours**; wall ≈10–15 min at 8 workers.
- **Cap: 2.0 core-hours and 60 wall-minutes.** CPU time metered via
  process_time in workers (summed) plus wall reported separately.
  Stop-and-report to Critic if projections exceed caps before spending.

## Explicit path after O0

- PASS (CI lower > 0): B becomes candidate for external confirmation —
  a separate preregistered Macondo-anchor panel (4 games/cluster per
  whitepaper §7.1) with its own signed budget, and any default change
  only through CONSTRAINTS.md / CHAMPION_REGISTRY.md / DECISION_LOG.md
  adoption authority. H2H victory alone is **not** a strength claim
  over Macondo/Quackle and will not be reported as one.
- FAIL: deeper-classical direction closes; report negative result with
  CIs; O1 allocation screen is not auto-started (separate gate).

## Tooling

Runner: `docs/research/architecture/tools/o0_panel.py` (written after
Critic PASS on this preregistration; flags/configs only, no engine
changes). Results: `O0_RESULTS.json` + report
`NEURAL_RESET_O0_REPORT_2026-12-31.md`, committed with explicit paths.
