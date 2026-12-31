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

## Prior-evidence matrix (required reading before ranking)

| Option | Prior evidence in repo | Status |
|---|---|---|
| O1 allocation | M-749: paired sequential halving at equal 192 evaluations on 240 synthetic cases — small favorable regret deltas but advancement **failed** practical threshold; no Scrabble inference. M-758: parallel paired-allocation screen invalid compute match (descriptive only). M-759: fixed-root parallel allocation, equal 12-root/96-eval support; mixed underpowered (+22 mean from +72/−28), no promotion. RECONSIDERATION_2026-12-27 item 4 **rejects** adaptive/sequential-halving + CRN as immediate seed route (M-1481 equal-work two-stage allocation selected worse held-out reference value −0.356 at 3/48 changes). | Negative prior; retest only with recorded material difference (below) |
| O2 posterior racks | RECONSIDERATION item 2: posterior variants closed/crushed (M478/M484, M1390/M1421, EX-243/244/257-259 cited there); requires calibrated posterior on fresh public histories, not a tweak. | Negative prior; deferred larger project |
| O3 endgame allocation | Anytime exact endgame exists and is audited (M0); PEG1 family M797–803 had resource/scheduling failures; pre-endgame table M1416 regressed (RECONSIDERATION item 5). | Negative prior for table/P EG variants; allocation-threshold question remains open but low EV |

Material difference claimed for an O1 retest (must be stated, not
assumed): the prior allocation tests were synthetic-case, small-root,
or invalid-compute experiments; O1 as preregistered uses the current
depth-2 court (candidates=12, trials=8) on real positions with
matched trials *and* matched clock, full-game-relevant terminal-spread
evaluation, and a powered promotion rule. If the Critic judges this
difference immaterial, O1 should not run.

## Options (ranked by expected value per core-hour)

### O0 — Direct deeper-classical-search confirmation (ranked first)

Confirm or refute the M0 pilot signal with a powered H2H panel:
depth-2/candidates=12/trials=8 vs depth-1 court at matched 1 s clock,
250 clusters (sized from pilot spread SD 56.3 for +10). Pilot point
estimates were spread +10.83 (SE ≈5.63, 95% CI ≈[−0.2, +21.9] —
crosses zero) and MP +0.15 (SE 0.066, CI ≈[+0.02, +0.28]) over
100 clusters: an unconfirmed ~1.9–2.3 SE signal, not an established
gain. EV: highest of the options because the configuration already
exists, the effect if real is large (+10 spread ≈ panel-detectable),
and cost is bounded (≈250 clusters × 2 games × ~8 CPU-s ≈1.1 core-h
at 1 s clock, from M0 measured rates). This is a confirmation panel,
not new mechanism search; promotion gate predeclared in its own
preregistration (paired spread CI lower > 0 primary).

### O1 — Simulation-budget allocation across candidates (second, conditional)

Sequential-halving / adaptive allocation already exists in the Rust
search (`sequential_halving` flag, wide-paired allocator). Contrary to
the first revision of this memo, it *has* prior negative evidence
(matrix above: M-749/M-758/M-759/M-1481, RECONSIDERATION item 4);
retest is justified only by the recorded material difference.
Hypothesis: reallocating the same rollout budget from uniform
per-candidate trials to staged elimination improves move choice at
fixed clock, because early trials identify losers cheaply. Bounded
screen: offline 240-root × 16-world evaluation (power-strengthened,
see preregistration: promotion requires clustered-CI lower bound
≥ +2.0 spread, the minimum meaningful effect, not a point estimate
alone) comparing matched uniform vs halving allocation at depth-2.
Cost: screen ≈15 min CPU; panel (if promoted) ≈249 clusters × 2 games
× ~8 CPU-s ≈1.1 core-h at 1 s clock, sized from M0 SDs.
Risk: prior allocation tests already failed to advance (M-749) or were
invalid/mixed (M-758/M-759); plus the recurring lesson that screen
gains may not survive full-game play. Cheap insurance only.

### O2 — Opponent-rack posterior sampling in reply simulation

`posterior_racks` support already exists in the native search entry
point, but prior posterior routes were closed/crushed (matrix above:
RECONSIDERATION item 2; M478/M484, M1390/M1421, EX-243/244/257-259) and
the reconsideration requires a calibrated posterior on fresh public
histories plus depth-1 integration — a larger project, not a screen.
Hypothesis (unchanged): sampling opponent racks from the public posterior
(unseen pool conditioned on board/rack history) instead of uniform
unseen draws improves reply estimates; same power-strengthened screen
shape as O1 if ever pursued. Cost: screen ≈10 min; panel as above if
promoted. Risk: extensive prior negative evidence; posterior quality
depends on inference approximations; effect size unknown. Ranked below
O0/O1 unless Critic identifies a material difference from the closed
posterior variants.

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

Ranked order: **O0 confirmation first** (preregistered powered H2H
panel, 250 clusters, ≈1.1 core-h); O1 screen only if the Critic accepts
the recorded material difference from M-749/M-758/M-759/M-1481 and the
strengthened promotion rule (240 roots, CI-lower ≥ minimum meaningful
effect +2.0); O2/O3 held given prior negative evidence. No execution
until Critic gate on this memo + the relevant preregistration.
