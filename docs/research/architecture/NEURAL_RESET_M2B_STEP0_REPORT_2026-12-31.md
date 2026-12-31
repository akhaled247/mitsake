# Neural Reset M2b Step 0 Report — Exit Decision: HALT Option H Phase 1 (2026-12-31)

**Authority:** M2b Plan Revision 2 (`NEURAL_RESET_M2B_PLAN_2026-12-31.md`),
Step 0 only (D1–D3, ≤1 core-hour, train/val + small probe, test split
untouched, no new games). Artifacts: `M2B_D12.json` (tools/m2b_d12.py),
`M2B_D3.json` (tools/m2b_d3.py). Measured cost (per artifacts): D1+D2
process_time **10.625 CPU-s** (wall 6.465 s); D3 wall 142.4 s at
8 workers ≈0.32 core-h modeled (parent process_time 0.3 s understates
worker CPU on this host; modeled from wall×workers and probe rollout
rates). **Total Step 0 ≈0.32 core-hours ≤ 1 core-hour cap.** No
test-split access occurred in D2/D3
(D1 reports already-published M2 test aggregates only).

## D1 — Forensic / baseline / schema audit

- M2 val vs test (stored + recomputed val): val NDCG S1 0.7303 / S2
  0.7332 / S3 0.7336; test NDCG S3 0.73235 vs tuned 0.73013 (rel
  +0.30%, clustered CI [−0.31%, +0.93%]); test top-1 S3 0.19003 vs tuned
  0.19426 (rel −2.18%, CI [−8.47%, +4.48%]).
- Brier +80.6% identification: WH baseline = Newton logistic (λ=1.0) on
  classical subset raw features [equity/50, score/50, leave_after/20]
  + intercept, trained on train Ywin soft labels, Platt-scaled on val —
  identical procedure to WH. WH itself is **pooled** linear logistic on
  standardized [root(20), action(13)] with **no interactions**; pure
  state features cancel within-position for ranking (WH ranking is used
  only via its probability head for Brier, where pooling is correct).
- Schema: 20 root + 13 action features; only explicit root interaction
  is `margin_x_sqrt_unseen`; bilinear S2/S3 add rank-8/16 state×action
  interactions. Quantified ranking source on val: S1 action-only argmax
  agreement with full S1 = **1.000** (root features cancel exactly in
  additive linear model); bilinear NDCG gain over S1 = +0.0028 (S2) /
  +0.0033 (S3) — negligible.
- Frozen baselines for any future cycle: tuned classical ranking =
  SPSA weights from M2 (recorded in M2_RESULTS.json); classical-feature
  ridge subset = [equity/50, score/50, leave_after/20, bias], ridge
  alpha=10 unpenalized bias (M2 addendum definition). Candidate vs
  classical-ridge share overlapping features; margin comparisons use
  MAE (not RMSE-gated) per plan §3.
- Unused games: pool 20,000 seeds; unique labeled games 8,946
  (train 7,186 / val 877 / test 883); **unused = 11,054 games**,
  disjoint from test by construction.
- M1 rollout cost: phase-matched probe finish-only 51.6 ms mean
  (construct+finish 51.5 ms); generation ran 8 workers (process pool),
  manifest wall 18,947 s.

## D2 — Nonlinear residual + objective diagnostics (val only)

| Model (val) | NDCG@5 | Top-1 | Mean regret | Regret gain vs tuned (clustered CI) |
|---|---:|---:|---:|---|
| Tuned classical (SPSA) | 0.73141 | 0.20338 | 26.365 | — |
| S1 linear refit | 0.73033 | 0.19831 | 26.495 | −0.130 [−0.697, +0.430] |
| Nonlinear residual (tanh-256 random features) | 0.72970 | 0.20591 | 26.897 | −0.532 [−1.295, +0.276] |
| Pairwise logistic (Δaction) | 0.72980 | 0.20084 | 26.746 | −0.381 [−1.237, +0.487] |
| WH ranking | 0.72930 | 0.19831 | 26.644 | — |

No nonlinear or objective-change signal on val: every variant is within
noise of (or below) tuned classical. Exit branch per plan §2-D2:
nonlinear/linear flat **and** teacher headroom unreliable (D3) → halt.

## D3 — Teacher reliability + oracle headroom probe (150 train positions)

T2 teacher (candidate → max-score reply → static continuation), K=8
(static top-6 + best exchange + pass), W=8 common worlds per position,
replayed train positions verified against M1 npz root features
(max abs diff ~1e-7 on spot checks; 150/150 positions valid).

- **Split-half top-1 agreement (4 vs 4 worlds): 0.22** — far below the
  predeclared ≥0.70 threshold. With K=8 candidates, W=8 worlds cannot
  identify the best candidate reliably; label noise at this fidelity
  dominates any learnable ranking signal. (Chance agreement ≈0.125.)
- Oracle spread regret gain vs tuned classical: **+23.98 mean**
  (95% position-bootstrap CI [+20.09, +28.08]) — passes the ≥+2.0
  threshold, but this is the max over 8 candidates on the *same* 8
  worlds used to select it (post-hoc max bias, cf. M1 recall addendum);
  it does not rescue the reliability gate.
- **Predeclared go threshold: NOT met** (agreement 0.22 < 0.70).

## Exit decision (predeclared rule applied)

**Owner decision (2026-12-31): Step 0 evidence fully accepted; Option H Phase 1
remains halted. No M2b Steps 1–2, no M3, and no further cycles without explicit
owner re-approval.**

Per plan §2-D3: "If either fails, halt Option H Phase 1; do not generate
M2b labels." Agreement fails decisively. **Option H Phase 1 is halted.**
No M2b labels will be generated, no M3 work starts, and no further M2x
cycle is proposed without explicit owner re-approval. This report
serves as the Phase-1 negative-results record: (i) 18 panel failures
at achieved power are consistent with null effects plus 3 harmful
mechanisms (M-1); (ii) static shortlist recall is already 99% at K=20
with dropped winners carrying ≈+0.29 spread/position expected value
(M-1); (iii) learned margin rankers do not beat tuned classical ranking
on held-out data (M2); (iv) W=8 teacher labels cannot reliably identify
the best of 8 candidates (split-half agreement 0.22), so deeper-label
redesigns would need an order-of-magnitude more worlds per position —
outside the remaining M2b budget (~6.9 core-h would buy ≈500k
rollouts ≈ 2× the W=8 volume at K=8, still far from reliability) — and
are not pursued under this plan.

Remaining budget state: M1 modeled ≈31–32 core-h (wall×8 upper bound
42.1), M2 0.114 core-h, Step 0 ≈0.32 core-h — all inside whitepaper caps.
D3 reliability was measured on the spread objective only; win-rate
(split-half) reliability was not measured in this probe.
Track B (ENABLE1) remains unstarted and conditional as recorded at M-1.
