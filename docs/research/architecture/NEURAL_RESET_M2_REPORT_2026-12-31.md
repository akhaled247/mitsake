# Neural Reset M2 Report (2026-12-31)

**Stage:** M2 model training/evaluation per
`NEURAL_RESET_M2_PREREG_2026-12-31.md` (Critic PASS f62f01b4).
Tool: tools/m2_train.py; results `M2_RESULTS.json`; descriptive addendum
`M2_ADDENDUM.json`. **Verdict: FAIL** — the preregistered gate is not
met (ranking vs tuned baseline, batch-1 latency). Per whitepaper stop
rules: no extra sweeps; M3 held pending Critic/owner decision.

## Selection (val only, single test look)

Val NDCG@5: S1 0.73035 (top1 0.1983), S2 0.73315 (0.2000),
S3 0.73362 (0.2051) → **S3 selected** (bilinear r=16). Test was touched
once, for S3 + WH + baselines only.

## Preregistered gate results (test, point estimates + clustered CIs)

| Gate | Result | Verdict |
|---|---|---|
| MAE rel improvement ≥2% vs tuned | +71.8% (CI [+69.9%, +73.5%]) | PASS* |
| RMSE rel ≥2% | +73.3% (CI [+71.2%, +75.2%]) | PASS* |
| NDCG@5 rel ≥0.5% | +0.30% (CI [−0.31%, +0.93%]) | **FAIL** |
| Top-1 rel ≥0.5% | −2.18% (CI [−8.47%, +4.48%]) | **FAIL** |
| WH Brier ≥1% rel | +80.6% (0.0242 vs 0.1247) | PASS |
| WH calibration slope ∈ [0.9,1.1] | 1.031 | PASS |
| Latency batch=1 ≤10 µs/cand | 14.9 µs/cand | **FAIL** |
| Latency batch=16 ≤10 µs/cand | 1.68 µs/cand | PASS |

\* Scale caveat (material): the preregistered tuned baseline is the
SPSA *ranking* score, whose raw scale is not a margin prediction, so
its MAE (71.1) ≈ train-mean MAE (71.3) ≈ static-equity MAE (71.1) —
the MAE/RMSE "improvements" are largely scale artifacts. The
meaningful margin-scale comparator (classical-feature ridge, train-fit)
gives test MAE 70.07 / RMSE 95.76 / NDCG 0.72869 / top1 0.19510
(`M2_ADDENDUM.json`, descriptive only): vs it, S3 still improves MAE by
71.4% and NDCG by +0.50% (borderline), but top-1 remains worse (−2.6%).
The preregistered verdict stands on the ranking/latency failures
regardless of which baseline MAE is used; no criterion was changed
after seeing outcomes.

Test absolutes: selected MAE 20.06 / RMSE 25.91; NDCG@5 0.73235
(tuned 0.73013, static 0.72977); top-1 0.19003 (tuned 0.19426, static
0.19595). NDCG denominators: IDCG=0 excluded 3/1187 test positions
(denominator 1184) and 1/1186 val positions, per preregistration. Val→test ranking generalization is essentially flat: the
learned models barely move ranking over the tuned classical score
despite large margin-scale fit gains — consistent with the M-1 recall
finding that within-shortlist ordering headroom over static equity is
small under static-continuation labels.

## Training audit

- Solvers converged: WH Newton 8 iters (grad 1.9e-17), baseline WH 4,
  Platt 8, calibration 8 — all ≤1e-16 grad norms (M2_RESULTS.json).
- SPSA tuned weights (train NDCG): [0.998, 0.012, −0.030, 0.0005] —
  effectively static equity alone; the classical subset carries almost
  no ranking signal beyond equity on train.
- Sizes/DOF: S1 34 DOF/136 B, S2 298/1,192 B, S3 562/2,248 B — all
  ≤200 KB and ≤5,000 DOF.
- Compute: wall 190.4 s; process_time 409.9 CPU-s (0.114 core-h,
  numpy-multithreaded) — inside the 8 core-h M2 cap and ≤96 M1+M2.
  No extra sweeps were run (exactly the 4 preregistered configs).

## Latency

Batch-1 inference (numpy, features precomputed): 14.9 µs/candidate —
**fails** the ≤10 µs gate (per-call construct+dot overhead dominates);
batch-16 amortized 1.68 µs/candidate passes. End-to-end Python feature
extraction (3.75 ms/call, M0) remains the dominant cost and is scoped
to M3 Rust integration per the confirmed M2/M3 latency split.

## Recommendation

Stop/pivot per §8: do not advance to M3 on this evidence. Options for
owner/Critic decision: (i) accept M2 negative result (ranking headroom
over tuned classical score is <0.5% under static-continuation labels;
margin-scale fit does not convert to ranking), (ii) redesign labels
(win-probability-primary or deeper-search labels) as a new preregistered
M2b — requires explicit re-approval, not a silent extension. No M3
work started.
