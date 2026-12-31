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
candidates are used. No refitting on val/test; hyperparameter selection
among the ≤4 preregistered sweeps uses val only; test is touched once
per sweep config for the gate metrics (clustered CIs by game_seed).

## Sweeps (exactly 4 model configurations, no further tuning)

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
- **S4 — linear ridge + logistic win head:** S1 ridge for margin;
  L2-logistic (C=1.0, saga/lbfgs via sklearn if available, else
  closed-form Newton implemented in-script — availability checked and
  recorded) on [root, action] for win prob (tie=0.5 handled as sample
  weight split? No: logistic trained on sign(margin) with ties dropped,
  probability calibrated by Platt scaling fit on val).

Each sweep is one config; selecting the best sweep by val top-1/NDCG is
the only selection. No additional sweeps after seeing test.

## Baselines (frozen, comparison targets)

- **Static-equity top-1:** score = action feature `equity/50`.
- **Tuned classical shortlist:** ridge (alpha=10) on classical subset
  features only [equity/50, score/50, leave_after/20] fit on train —
  the tuned classical ranking baseline (no root/state features, no
  bilinear terms).
- **Train-mean:** constant train mean margin (MAE/RMSE floor).

## Metrics and gate (test split, game_seed-clustered bootstrap)

Bootstrap over test game seeds (883 games, 20,000 resamples, seed
1878100001) for all CIs.

- Primary: relative margin MAE and RMSE improvement of selected sweep
  vs tuned classical baseline (gate: both ≥2% relative, CI reported).
- Ranking: top-1 accuracy (argmax predicted vs argmax label mean among
  Cmask candidates) and NDCG@5 (gain = label mean − per-position min
  label mean, clipped ≥0; DCG over predicted ranking) — gate ≥0.5%
  relative improvement over tuned baseline on both (top-1 relative %
  and NDCG relative %).
- Win head (S4 only, if selected or reported): Brier vs tuned-baseline
  prob (logistic on classical subset) ≥1% relative improvement;
  calibration slope on test ∈ [0.9, 1.1] (logistic recalibration of
  logit(pred) on test outcomes, slope reported with clustered CI).
- No regression in calibration (ECE reported descriptively).

## Latency / size / Rust plan

- Model size: float32 params ×4 B (S1 ≈0.2 KB, S2 ≈1.3 KB, S3 ≈2.4 KB)
  — all ≤200 KB; DOF ≤5,000 enforced by construction above.
- Inference latency: numpy per-candidate dot-product latency measured
  batch=1 and batch=16 (target ≤5–10 µs/candidate linear) — reported,
  not gated in M2.
- Feature-cache requirement carried from M0 probe (Python
  post_reply_features 3.75 ms/call): M3 integration must compute root
  features once per turn in Rust (≤1 ms/turn cache budget) and
  per-candidate features inside the ≤5–10 µs budget; M2 does not
  implement Rust inference (no engine changes in M2). Leakage: features
  are the frozen M1 schema (public only, T1–T4 verified at M1).

## Budget (signed)

CPU time metered via time.process_time() plus wall time reported
separately (per Critic M1 note). Fits are closed-form numpy on
9,627×16 rows — expected <1 core-hour total. **Cap: M2 ≤8 core-hours**
(inside the ≤96 M1+M2 whitepaper cap given M1 modeled ≈31–32 core-h,
wall×8 upper bound 42.1 core-h). Stop-and-report if exceeded.
Local CPU only, no new dependencies (sklearn used only if already in
venv; otherwise in-script Newton logistic — recorded in report).

## Stop rules

If no sweep meets the gate on test: stop/pivot per whitepaper (report
negative result with clustered CIs; no extra sweeps, no seed shopping).
M3 starts only after Critic PASS on the M2 report.
