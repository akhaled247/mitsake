# Neural Reset M2 Preregistration (2026-12-31)

**Authority:** owner approval of all M stages; Critic PASS on M1 dataset
(faeee126) and M0 report. Whitepaper §5.4/§8 M2 gate: held-out ≥2%
relative margin MAE/RMSE improvement and ≥0.5% top-1/NDCG over tuned
classical shortlist ranking; if win-probability head is used, ≥1%
relative Brier improvement and calibration slope 0.9–1.1; ≤4 sweeps;
≤96 core-hours M1+M2 total; model ≤200 KB, ≤5,000 DOF, eval ≤5–10 µs
(linear). Track A data only (M1 dataset, hashes in M1_MANIFEST.json).

## Data and splits

Frozen M1 npz (12,000 positions; split_code 0=train 9,627 / 1=val 1,186 /
2=test 1,187; game-seed disjoint, Critic-verified). Only Cmask=1
candidates are used. No refitting on val/test, with two declared
exceptions: (i) Platt calibration of the win head is fit on val (its
purpose; test untouched), and (ii) the SPSA classical baseline is tuned
on **train** (below), not val. **Selection rule (single test look):**
the margin sweep is selected on val only among S1–S3 (primary val
metric: NDCG@5 as defined below, tie-break higher top-1, then lower
config index); test metrics are computed **once, for the selected
margin sweep, the always-evaluated win head (WH), and the baselines
only** — no other sweep's test metrics are computed, so there is
exactly one test look per selected configuration. Clustered CIs by
game_seed accompany every test number.

## Sweeps (3 margin configurations + 1 always-evaluated win head, no further tuning)

Features standardized by train-split mean/std (per-feature, fit on train
only; action features standardized over train candidate rows with
Cmask=1). Ridge solved in closed form (numpy lstsq/solve), intercept
unpenalized, sample weights = candidate mask.

- **S1 — linear ridge Q:** concat[root(20), action(13)] → margin mean.
  alpha=10. DOF 34.
- **S2 — bilinear ridge r=8:** S1 features + sᵀUVᵀa interactions
  (U:20×8, V:13×8, fit by alternating least squares, 20 iterations,
  ridge alpha=10 on all blocks). DOF ≈298.
- **S3 — bilinear ridge r=16:** as S2 with r=16, alpha=30. DOF ≈562.
- **WH — win head (always evaluated, not part of margin selection):**
  win-probability head trained on the stored **Ywin soft labels**
  (fractional win rate over W=8 worlds, tie=0.5) with an in-script
  Newton logistic solver (L2 λ=1.0 on non-intercept weights; sklearn
  is absent from the venv, so no external solver is used) minimizing
  soft-label cross-entropy −[y·log p + (1−y)·log(1−p)] on
  [root, action] features; Platt scaling (single-feature logistic on
  val logits) fit on val and applied to test. Baseline win-prob model
  for the Brier gate: identical Newton logistic on the classical
  subset features [equity/50, score/50, leave_after/20] only.

Each margin sweep (S1–S3) is one config; selecting the best margin sweep
by val NDCG/top-1 is the only selection. No additional sweeps after
seeing test.

## Baselines (frozen, comparison targets)

- **Default heuristic (named):** the deployed classical shortlist
  ranking — score = action feature `equity/50` (static-equity top-1,
  the champion court's candidate ordering).
- **Tuned classical shortlist-weight baseline (mandated tuning):**
  SPSA tuning of weights w over [equity/50, score/50, leave_after/20,
  bias] maximizing **train** NDCG@5 ("fast simulations" = the labeled
  train split; no new rollouts; val is reserved for sweep selection and
  Platt calibration only), deterministic seed 1878100002, 200 SPSA
  iterations, perturbation c_k = 0.05/(1+k)^0.101, step a_k =
  0.10/(1+k+A)^0.602 with A=20 (standard gains, recorded verbatim in
  the training script). Init w=(1,0,0,0). Tuned weights reported.
  The gate comparison is against this tuned baseline; the default
  heuristic is reported descriptively.
- **Train-mean:** constant train mean margin (MAE/RMSE floor).

## Metrics and gate (test split, game_seed-clustered bootstrap)

Bootstrap over test game seeds (883 games, 20,000 resamples, seed
1878100001) for all CIs.

Gate criteria are **point estimates on test** for the single selected
sweep (clustered CIs reported alongside; no CI-lower-bound condition):

- Primary: relative margin MAE and RMSE improvement of selected sweep
  vs tuned classical baseline — gate: **both ≥2% relative**.
- Ranking: top-1 accuracy (argmax predicted vs argmax label mean among
  Cmask candidates; predicted ties broken by candidate index) and
  NDCG@5 — gate: **≥0.5% relative improvement over tuned baseline on
  both**. NDCG definition (per position): gains g_i = max(0, Ymean_i −
  min_j Ymean_j) over Cmask candidates; DCG@5 = Σ_{r=1..5} g_{π(r)} /
  log2(r+1) over the predicted ranking π (stable tie-break by candidate
  index); IDCG@5 from gains sorted descending; NDCG = DCG/IDCG (0 if
  IDCG=0, excluded positions counted and reported); metric = mean over
  positions.
- Win head (WH): **mandatory gate, always evaluated** (decoupled from
  margin selection so it cannot be vacuous) — Brier vs tuned-baseline
  prob (Newton logistic on classical subset, above) ≥1% relative
  improvement AND calibration slope on test ∈ [0.9, 1.1] (logistic
  recalibration of logit(pred) against Ywin soft outcomes). M2 passes
  only if the selected margin sweep meets its gates AND WH meets both
  of these.
- ECE reported descriptively (no calibration-regression gate).

## Latency / size / Rust plan

- Model size: float32 params ×4 B (S1 34 params ≈0.14 KB, S2 298 ≈1.19 KB,
  S3 562 ≈2.25 KB) — all ≤200 KB; DOF ≤5,000 enforced by construction.
- Inference latency **gated**: warmed numpy float32 inference per
  candidate (dot products incl. bilinear terms, features precomputed)
  measured at batch=1 (2,000 reps) and batch=16 (500 reps): mean
  per-candidate latency must be **≤10 µs** in both modes for the
  selected sweep. Scope (Critic-confirmed): the M2 gate covers model
  inference math only; end-to-end Python feature extraction (3.75 ms/call,
  M0 probe) cannot meet any µs budget and is owned by the M3 Rust/cache
  integration (≤1 ms/turn root cache + ≤5–10 µs/candidate in-Rust
  targets from §5.1, gated end-to-end at M3). No owner waiver needed
  under this scoping.
- Feature-cache requirement carried from M0 probe (Python
  post_reply_features 3.75 ms/call): M3 integration must compute root
  features once per turn in Rust (≤1 ms/turn cache budget) and
  per-candidate features inside the ≤5–10 µs budget; M2 does not
  implement Rust inference (no engine changes in M2). Leakage: features
  are the frozen M1 schema (public only, T1–T4 verified at M1).

## Budget (signed)

CPU time metered via time.process_time() plus wall time reported
separately (per Critic M1 note). Fits are closed-form numpy on
9,627×16 rows — expected <1 core-hour total. **Caps: M2 ≤8 core-hours,
≤7 calendar days execution window** (inside the ≤96 M1+M2 whitepaper
cap given M1 modeled ≈31–32 core-h, wall×8 upper bound 42.1 core-h).
Stop-and-report if exceeded. Local CPU only, no new dependencies
(sklearn is absent from the venv, verified at M1; logistic uses the
in-script Newton solver above).

## Stop rules

If no sweep meets the gate on test: stop/pivot per whitepaper (report
negative result with clustered CIs; no extra sweeps, no seed shopping).
M3 starts only after Critic PASS on the M2 report.
