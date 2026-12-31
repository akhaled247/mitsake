# Neural Reset Phase 2 Options Memo (2026-12-31)

**Status:** for Critic gate before any execution. Hard boundaries in
force: Option H Phase 1 halted (M2/M2b evidence), no M3, no Phase 2/RL
build-out, no further Option H cycles without explicit owner
re-approval, no old experiment-tree execution, Track A local only,
CPU-only, no new dependencies.

## What the Phase-1 evidence rules in and out

- **Ruled down:** learned margin/win ranking from W=8 static-continuation
  labels (M2 ranking gates failed; split-half reliability 0.22). Any
  label-based learning at this fidelity is noise-limited.
- **Ruled in (only positive classical signal found):** deeper classical
  search. M0 pilot: depth-2/candidates=12/trials=8 (B) vs depth-1 court
  (A) at a matched 1 s clock: paired spread +10.83 and MP +0.15 over
  100 clusters (SDs 56.3 / 0.661). Not a confirmation (pilot purpose was
  SD measurement; B has ~2× candidates and depth-2), but it is the
  largest classical-config effect observed anywhere in the program.

## Options (ranked by expected value per core-hour)

### O1 — Simulation-budget allocation across candidates (recommended first)

Sequential-halving / adaptive allocation already exists in the Rust
search (`sequential_halving` flag, wide-paired allocator) but was never
screened head-to-head at matched total simulations. Hypothesis:
reallocating the same rollout budget from uniform per-candidate trials
to staged elimination improves move choice at fixed clock, because
early trials identify losers cheaply. Bounded screen: offline
120-root × 16-world evaluation (Tier-1 style, fresh seeds) comparing
champion court vs matched-budget halving allocator; gates: spread vs
control > 0 point estimate, spread vs native ≥ +2.0 (MEME), MP > 0 —
promotion only to a powered H2H panel sized from M0 SDs (249 clusters
for +10 spread). Cost: screen ≈10 min CPU; panel (if promoted)
≈249 clusters × 2 games × ~8 CPU-s ≈1.1 core-h at 1 s clock.
Risk: allocation gains may not survive full-game Macondo play (the
recurring Tier-2 lesson); the screen is cheap insurance before panel.

### O2 — Opponent-rack posterior sampling in reply simulation

`posterior_racks` support already exists in the native search entry
point. Hypothesis: sampling opponent racks from the public posterior
(unseen pool conditioned on board/rack history) instead of uniform
unseen draws improves reply estimates. Same screen shape as O1
(champion court ± posterior racks, matched trials/deadline). Cost:
screen ≈10 min; panel as above if promoted. Risk: posterior quality
depends on inference approximations; effect size unknown.

### O3 — Exact-endgame allocation

Anytime exact endgame already exists (M0-audited). Remaining headroom
is in *when* to invoke exact solving vs heuristic at bag ≤ 7 — a
threshold/allocation question, testable offline on pre-endgame
positions with exact oracle values. Cheaper to screen than O1/O2
(short rollouts) but expected effect is confined to late-game
positions; EV lower.

### Explicitly not proposed

- Deeper/wider label generation for learned ranking (blocked by D3
  reliability at feasible budgets; would need ~10× worlds).
- Track B / ENABLE1 execution (license + Macondo-compatibility smoke
  test still open; separate owner decision).
- Any continuation of the old experiment tree or M3.

## Recommendation

Approve O1 screen preregistration (120 roots × 16 worlds, fresh seeds,
gates as above, ≤1 core-hour screen budget); O2 only if O1 shows no
allocation headroom and Critic agrees. Panel promotion requires the
screen to pass all legs, then a powered H2H panel sized from M0 pilot
SDs with Critic-verified preregistration. Total at-risk spend before
any panel: ≤1 core-hour.
