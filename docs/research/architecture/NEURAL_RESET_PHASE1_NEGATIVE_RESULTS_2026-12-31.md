# A Negative Result for Low-End Learned Evaluation in Scrabble:
## Eighteen Failed Panels, a Shortlist Headroom Audit, and a Label-Reliability Bound

**Status:** Phase 1 negative-results/methods manuscript (Mitsake neural
reset, Track A local NWL23/KLV2). Companion artifacts and exact hashes:
`reproducibility/README.md` in this directory. No strength claim is made;
no restricted assets (NWL23/KLV2 bytes) are redistributed.

### Abstract

We report a pre-registered, gate-controlled test of the hypothesis that a
tiny learned evaluator (ridge/bilinear Q(s,a), ≤562 DOF) inside classical
search improves Scrabble play on a CPU-only mid-tier host (Ryzen 7 PRO
8840HS; no low-end claim is made — whitepaper §7.3 requires a named
lower-end CPU test before any low-end claim). Across 18 paired
seat-swapped panels against a pinned Macondo build (11 gated 160-cluster
panels plus 7 development panels), no candidate ever passed its gate:
11/11 gated panels failed, mostly with confidence intervals crossing
zero at observed minimum detectable effects of ≈0.09 match points
(win-rate fraction; ≈9 percentage points of win rate) and
≈17 spread points (160 clusters). A 600-position shortlist audit shows a
deep classical oracle's winner lies in the static top-10 in 97.7% of
positions (top-20: 99.0%), and dropped winners carry only ≈+0.29 spread
points of expected rescue value (positive-diffs-only upper-bound estimate). A model trained on 12,000 positions ×
16 candidates × 8 worlds improves margin fit substantially (MAE 20.1;
the preregistered MAE comparator was an SPSA ranking score — a ranking
score has no margin scale, so its MAE ≈ the train-mean MAE — and the
70.1 classical-feature ridge figure is a post-hoc descriptive
addendum) yet does not improve held-out ranking over a tuned classical
shortlist (NDCG@5 +0.30%, top-1 −2.18%; batch-1 latency also failed).
The M1 label file contains KLV2-derived feature values
(leave/equity features computed with the local KLV2 table under
Track A) and is local-only, not cleared for public release. Finally,
a teacher split-half probe shows 8-world rollouts identify the best of
8 candidates reliably only 22% of the time (predeclared threshold 70%),
so label noise at feasible fidelity dominates any learnable ranking
signal. We halt the learned-evaluator phase and document the full
evidence chain, budgets, and reproduction commands.

## 1. Introduction

Mitsake is an open-source Scrabble engine whose champion is a classical
depth-1 search (6 candidates × 4 trials, static-equity shortlist,
max-score replies, exact endgame). The neural-reset whitepaper
(Rev. 2.2, 2026-12-30) proposed testing a cache-resident tiny learned
evaluator inside that search before any larger neural investment,
gated by an audit (M-1), a pilot/power study (M0), data generation
(M1), model training (M2), and a label-reliability diagnostic (M2b
Step 0). Every stage was preregistered, independently reviewed, and
committed with hashes. This manuscript reports the outcome: every gate
that could fail did, for identifiable reasons.

## 2. Methods

**Panels.** Paired seat-swapped clusters (one seed = one cluster, two
games per arm) against pinned `macondo-zig-auto` v1.0.8 + NWL23
(Macondo TF SIU, 5,000 ms movetime), matched 5,000 ms decision
deadline and 250 ms reserve on both arms, preserved racks across seat
swaps. Gated panels: 160 clusters. Primary metric: paired spread;
secondary: match points (win=1, tie=0.5). MDE uses
n = (2.80·SD/δ)² at 160 clusters with each panel's measured cluster SD.

**Screens.** Mechanism candidates were screened on fresh local seeds
(120 roots × 16 evaluation worlds, static continuation) under a
two-tier protocol: Tier-1 promotion required spread vs native ≥ +2.0,
spread vs control > 0, MP vs native > 0 (plus each mechanism's own
endpoint); only promotions earned gated Tier-2 panels.

**Shortlist audit.** 600 fresh positions stratified by bag phase;
static top-50 by equity vs a depth-2 classical oracle
(candidates=50, trials=16); recall@K and spread loss under 16-world
static-continuation evaluation for dropped winners; seed-clustered CIs.

**Learning.** M1 generated 20,000 self-play games (frozen opponent
mix) and labeled 12,000 positions × ≤16 candidates × 8 worlds
(1.536M terminal rollouts, static continuation, common worlds per
position). M2 fit four preregistered configs (linear ridge; bilinear
r=8/16 ALS; linear + soft-label logistic win head) with game-level
splits, selecting on val and touching test once.

**Reliability probe.** 150 train positions, K=8 candidates, W=8 common
worlds, T2 teacher (candidate → max-score reply → static continuation);
split-half (4 vs 4 worlds) top-1 agreement and oracle regret vs tuned
classical.

## 3. Results

### 3.1 Eighteen panels, zero passes

Control arms score MP 0.347–0.447 vs Macondo at 5 s. Gated-panel
deltas (candidate − control): spread means range −22.1 (A107, CI
entirely < 0) to +8.6 (VALUE-109, CI [−3.4, +20.8]); MP means −0.080 to
+0.058. Observed cluster SDs: MP 0.185–0.449 (RECOVERY-111's trigger-only
activation deflates its SD), spread 34–83 points. At 160 clusters the
panels could only detect ≈0.09 MP / ≈17 spread — every observed effect
sits inside that noise band except three significantly harmful
mechanisms (A106, A107, learned-guard). Across 94 tiered-protocol
screens, 6 promotions reached panels (5 completed verdicts —
A133/A141/VALUE-104/RECOVERY-111/VALUE-109 — plus RECOVERY-112 aborted
mid-panel; the other 6 gated panels were pre-tiered full-panel-directive
verdicts); under the null, the Tier-1
promotion legs alone (spread ≥ +2.0 at SE ≈2.5–3, plus correlated
legs) pass by chance often enough that six promotions are unremarkable
— a textbook winner's-curse setup, confirmed by Tier-2 sign flips
(e.g. RECOVERY-111: Tier-1 +3.13 → Tier-2 −1.37).

### 3.2 Shortlist headroom is small and concentrated

Deep-oracle recall: @6 95.2% (openings 87.5%), @10 97.7% [clustered CI
96.3–98.8%], @16 98.8%, @20 99.0%, @32 99.2%. Dropped@10 winners beat
the static top-1 pick by +11.4 mean spread (9/12 positive), but at a
2.3% drop rate the expected rescue value is ≈+0.29 spread/position.
Static top-K rarely drops the deeper winner with material loss;
within-shortlist ordering is the only plausible headroom, and it is
small.

### 3.3 Learned margin fit does not rank better

Selected model (bilinear r=16, 562 DOF, 2.25 KB): test MAE 20.06 vs
classical-ridge 70.07 and RMSE 25.91 vs 95.76 — large margin-fit gains.
But ranking vs the SPSA-tuned classical shortlist: NDCG@5 +0.30%
(CI [−0.31%, +0.93%]), top-1 −2.18% (CI [−8.47%, +4.48%]); vs the
classical ridge, NDCG +0.50% (borderline) and top-1 −2.60%. The win
head passes its gates (Brier +80.6% relative, calibration slope 1.03)
without improving move ranking. Batch-1 inference latency is
14.9 µs/candidate (gate ≤10 µs; batch-16 amortized 1.68 µs).

### 3.4 Eight-world labels cannot identify the best move

Split-half top-1 agreement across independent 4-world halves is
**22%** (chance ≈12.5% at K=8), against a predeclared 70% reliability
threshold. The oracle's apparent +24.0 spread regret advantage is a
post-hoc max over the same worlds. Together with §3.3, this bounds the
learnable signal at feasible label fidelity: margin regression can fit
expected values (MAE 20 vs 70) while *ranking* — the decision-relevant
quantity — remains noise-dominated at W=8.

## 4. Discussion

Three independent measurements converge: (i) panels at feasible sizes
cannot resolve the effect sizes these mechanisms produce; (ii) the
classical shortlist already contains the deep-search winner 99% of the
time at K=20, and dropped winners are worth ≈+0.3 spread/position in
expectation; (iii) rollout labels at affordable fidelity are too noisy
to teach ranking (split-half 0.22). Any one of these would cap Phase-1
returns; together they make the negative result overdetermined.
NOT claimed: that no learned evaluator could ever help (deeper labels,
win-probability-primary objectives, or Rust-native rollout engines at
100× Python fidelity are different experiments), or that the classical
baseline is optimal (depth-2 search did beat depth-1 by +10.8 spread
in the M0 pilot, SD 56.3 — search depth, not evaluation learning, was
the active ingredient there).

## 5. Reproducibility

All numbers derive from committed artifacts (hashes in
`reproducibility/README.md`): panel summaries (46 raw panel JSONs
audited), M0 pilot (100 clusters), M1 dataset (20,000 games; 12,000
positions × ≤16 × 8 labels; npz sha256
`5d682a4b86bd74c8ecf1f9949d235bf3b785d6ff586e74c733ccebb7f846289b`),
M2 results, and Step-0 diagnostics. Commands are listed in the
reproducibility package; generation is deterministic-seeded except
deadline-bound search choices, whose smoke-batch hash was verified
identical across reruns. NWL23/KLV2 assets are local-only and are not
redistributed; the M1 label file contains model features/labels derived
from local play, not lexicon bytes.

## 6. Limitations

Panel SDs are Macondo-anchor estimates; internal H2H SDs from the M0
pilot differ (spread 56.3, MP 0.661). The recall oracle is classical
depth-2 search, not ground truth, and its eval is static continuation.
Label reliability was measured on the spread objective only (win-rate
split-half unmeasured). Cargo unit tests could not be executed on the
audit host (documented DLL/embedded-Python failures); parity evidence
rests on Python suites against the shipped extension (29 + 11 targeted
tests passing, 15 pre-existing psutil collection errors unrelated).
