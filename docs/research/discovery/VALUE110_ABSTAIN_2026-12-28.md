# VALUE-110 training-support abstention and calibration shrinkage: local screen (gate failed, closed)

**Tree node:** VALUE-110 (parent A110); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Rare-regret
reduction point estimate passed (11.19%), but its CI crossed zero, transfer F
failed, and candidate spread failed vs native; route closed without
integration.**

Trained linear afterstate utility Q on 300 fresh randomized guarded games
`1336576001-1336576300` (4,937 states; 2,443 logged randomized decisions).
Calibration on 120 fresh static games `1336577001-1336577120` (1,994 states):
feature-standardized training-neighbor median distance `d0=1.2828`,
calibration p95 `2.0288`; piecewise alphas
`[1.000, 1.000, 0.955, 0.871, 0.842]`; global alpha0 `0.9508`. Above p95 the
candidate abstains fully to legacy margin (`alpha=0`).

Transfer on 80 fresh static games `1336578001-1336578080` (1,334 states):
candidate MSE **7102.08** vs global shrinkage **6981.84** (F **0.9831**, gate
>1 FAIL) and vs unshrunk Q **6978.13** (F **0.9825**); legacy MSE 8037.81.

Holdout: 80 fresh roots `1336580001-1336580800` (observed valid seed range
`1336580001-1336580140`; prefixes `(3,5,7,9,11,13)`, bag>=20, >=2 guarded
support plays), 12 selection worlds/root `1336590001-1336590960`, 16 evaluation
worlds/root `1336600001-1336601280`, native seeds `1336610001-1336610080`.
Candidate switch rate vs static top **0.5375**; equal-switch-rate matched
global alpha **0.85** (switch rate 0.5625; 9/80 candidate choices differ from
matched global). Root novelty mean 1.1311, q90 (rare decile threshold) 1.4051;
8 rare roots.

- Rare-decile regret: candidate **13.5781** vs matched global **15.2891**
  (reduction **11.19%**, gate >=10% point PASS) but delta CI
  **[-5.7500,+1.4219]** (upper<0 FAIL). Unshrunk rare regret 22.1563; static
  9.3438; native 10.9375.
- Overall regret: candidate **21.3742** vs matched global **21.8414**
  (not worse PASS); unshrunk 21.9313; static 21.1844; native 21.0406.
- Eval spread: candidate **-20.3391**, matched global **-20.8063**, unshrunk
  **-20.8961**, static **-20.1492**, native **-20.0055**. Candidate − native
  **-0.3336** (CI **[-3.9649,+3.2165]**; both native gates FAIL). MP candidate
  0.4086 vs native 0.4082.
- All 80 roots complete; select mean 10.41 s / max 17.98 s (8 workers); no
  integration, parity/clock claim, or default change.

Evidence: `VALUE110_ABSTAIN_PREREG_2026-12-28.md`,
`VALUE110_MODEL_FREEZE_2026-12-28.json`,
`VALUE110_TRAINING_EVIDENCE_2026-12-28.json`,
`VALUE110_WEIGHTS_2026-12-28.json`,
`VALUE110_DEV_DECISIONS_2026-12-28.jsonl.gz`,
`VALUE110_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/value110_abstain.py`.
