# Neural Reset M2b Plan — Revision 2 (Review Response)

**Date:** 2026-12-31  
**Status:** **HALTED — Option H Phase 1 is halted (owner accepted Step 0 evidence, 2026-12-31).**
Step 0 diagnostics met the predeclared halt rule (teacher split-half top-1 agreement 0.22 < 0.70;
M2 linear/nonlinear/objective diagnostics flat). **No M2b Steps 1–2, no M3, and no further
cycles without explicit owner re-approval.** Preserve all evidence.

## 1. Why this revision exists

The M2 gate failed (NDCG@5 +0.30%, top-1 −2.18% vs tuned classical; batch-1 numpy latency
14.9 µs > 10 µs). Whitepaper §8 stop rule was invoked, so M3 is held. Revision 1 of M2b was
rejected because it cut rollout volume 24×, halved W to 4, put an ungated +0.5% point-estimate
gate on a small test set, skipped teacher-reliability/headroom and nonlinear-residual
diagnostics, changed five variables at once, and retained a pooled-objective ranking flaw.

This revision replaces those parts with a cheap diagnostic gate first and a properly powered,
single-attempt conditional design second.

## 2. Step 0 diagnostics (authorized; ≤1 core-hour, val/train + probe only)

All Step 0 work uses the frozen M1 dataset/schema (no test-split access), adds no engine code,
and records exact `time.process_time()` core-seconds, wall-seconds, and commands.

### D1 — M2 forensic / baseline / schema audit (≤0.2 core-h)
- Report exact M2 val vs test top-1/NDCG@5 and clustered CIs; identify the exact baseline and
  feature subset that produced the reported Brier +80.6%; state whether WH was pooled vs
  within-position and whether any state×action interactions entered it.
- Audit M1 schema (known from repo): 20 root features + 13 action features. Root list includes
  only explicit interaction `margin_x_sqrt_unseen`; bilinear S2/S3 add rank-8/16 interactions.
  Pooled additive logistic/ridge cancels pure state features within a position; document this
  and quantify how much M2 ranking came from old bilinear interactions vs classical action
  features.
- Freeze exact baseline definitions: tuned classical ranking (SPSA weights from M2) and
  classical-feature ridge subset (e.g. score/equity/leave/bingo; state exact subset) versus the
  full M1 schema. If candidate and baseline share identical features, do **not** require
  RMSE/Huber improvement; use MAE or declare the subset difference explicitly.
- Report remaining **unique unused games** in the M1 20,000-game pool (M1 splits used
  7,186/877/883 = 8,946 seed groups; verify unique game pool and overlap against M1 test).
- Report measured M1 rollout `ms/rollout` in core-seconds and wall-seconds (from manifest/tools
  or the probe), and how many workers/cores produced the 5.26 h wall time.

### D2 — Nonlinear residual + objective diagnostic on M1 train/val (≤0.4 core-h)
- Train a small nonlinear residual model (existing deps only: torch CPU MLP or numpy feature
  expansion/boosted-stump probe; no new dependencies) on M1 train to predict
  `teacher_margin − classical_equity` or within-position centered labels; evaluate val
  top-1/NDCG@5 and paired spread regret vs linear/tuned classical. Keep it diagnostic (no test
  look, no sweep claim); record model size/compute.
- Compare pooled vs within-position conditional-logit/pairwise logistic ranking and WH ranking
  on M1 val only. Report whether the objective change alone has signal (this isolates objective
  from label depth).
- **Exit branch:** if nonlinear/objective signal is real on val → prefer an Option H #2
  capacity/objective prereg before/with label-depth work. If nonlinear and linear both flat
  while teacher headroom is also small → halt Option H Phase 1 and write the negative-results
  report.

### D3 — Teacher reliability + oracle headroom probe (≤0.4 core-h)
- **Existing M1 labels (W=8):** split worlds 4/4 and compute split-half top-1 agreement;
  compute oracle spread regret of the teacher's #1 versus tuned classical #1 on val only.
- **Small deeper-teacher probe:** 150 positions sampled from M1 train (never test), K_probe=8
  candidates including forced exchange/pass strata, W_probe=8 worlds with **common random
  numbers (CRN)** shared across all K candidates within each position. Use predeclared teacher
  **T2**: candidate play, then deterministic public-information opponent reply chosen by the
  fixed classical max-score/static-equity depth-1 policy, then static-equity continuation to
  terminal (Track A KLV2 leave allowed only locally; hidden true racks/bag never enter teacher
  features; worlds coherent with public view). Soft win rate = per-world match-point outcome
  (`1/0.5/0` for win/tie/loss) averaged over W worlds; never Jensen-convert averaged margins.
  Measure split-half top-1 agreement (two independent 4-world halves) and teacher oracle spread
  regret vs tuned classical. Record probe rollout core-seconds/wall-seconds.
- **Predeclared go threshold to even consider Step 1:**
  - split-half top-1 agreement **≥0.70** on the deeper probe, and
  - teacher oracle mean spread regret vs tuned classical **≥ +2.0 spread points/position**
    (game-seed/position bootstrap 95% CI lower > 0).
  If either fails, **halt Option H Phase 1**; do not generate M2b labels.

## 3. Conditional M2b layout (Steps 1–2; NOT authorized until Step 0 passes + Critic PASS)

If Step 0 supports continuing, submit a compact preregistration for **one** M2b cycle with the
following fixed properties (no post-hoc edits):

### Data / teacher
- **Positions:** fresh positions from verified disjoint game seeds (or, only if none remain,
  fresh games generated with identical frozen engine/config within the remaining budget).
  Record exact `train/val/test` game seeds and counts; test never touched until one final look.
- **Candidate set:** **K ≥ 12–16**, not K=8; include forced exchange/pass strata and diverse
  non-top-8 legal candidates to avoid selection bias toward tuned classical.
- **Rollouts:** **W ≥ 8** (never W=4); **CRN** across all K candidates within a position;
  `T2` teacher exactly as defined in D3; label both mean margin and soft win rate.
- **Power/size:** size `L_test` (and `L`) from the D3 probe's measured paired spread-regret SD
  and predeclared minimum meaningful effect; if the required labels exceed remaining M2
  budget, **stop and request owner budget** rather than reducing W or test size.

### Models / ranking objective
- Primary ranker: **within-position conditional-logit/listwise** (or pairwise) loss; a separate
  calibrated win-probability head may be trained for state-value Brier only. No pooled additive
  logistic as a ranker.
- Explicit state×action interactions/feature subset declared before training; compare against
  tuned classical ranking and classical-feature ridge baseline (exact feature subset frozen in
  Step 0). If Ridge vs Huber on identical features, gate MAE/Huber, not RMSE improvement.
- Limited predeclared models (≤4 configs, ≤5,000 DOF, ≤200 KB), selection on val only, one test
  look with game-seed-clustered CIs.

### Gates (all required for M2b PASS)
1. **Primary: paired spread-regret** reduction (model-selected vs tuned-classical-selected)
   on fresh test worlds: 95% CI lower > 0 and point estimate ≥ predeclared meaningful effect.
2. **Ranking:** NDCG@5 and top-1 relative improvements with **95% CI lower > 0** (and ≥0.5%
   relative point estimate only if test size is power-sized; otherwise sequential/CI rule only).
3. **Margin/calibration (separate):** MAE vs explicitly defined classical-feature ridge
   subset/Huber comparator; win-probability Brier + calibration slope with CIs/tolerance
   accounting for effective N positions; calibrators fit on val only.
4. **Latency:** tiny Rust scalar scorer for the selected linear/bilinear model sanity check
   **≤1 µs/candidate** batch=1 and batch=16 (precomputed features); **mandatory M3 entry
   benchmark** for root feature cache ≤1 ms/turn + per-candidate extraction+scoring ≤5–10 µs
   before any M3 panel spend. No waiver of end-to-end M3 latency.
5. Critic PASS on prereg, leakage/public-info checks, and final report.

### Budget / stop
- Combined **M2 + M2b ≤8 core-hours** total (M2 used 0.114 core-h). Step 0 ≤1 core-hour;
  remaining ~6.9 core-hours for conditional Steps 1–2; if power requires more, stop and ask
  owner—do not shrink W/test below predeclared power.
- Track A local only; Track B clean-room/ENABLE1 remains a separate open condition.
- If M2b fails: halt Option H Phase 1, write negative-results/methods report, choose Phase 2
  or negative-results paper; no further M2x cycles.

## 4. Exit decision and current action

Step 0 D1–D3 are complete and accepted (owner, 2026-12-31); see
`NEURAL_RESET_M2B_STEP0_REPORT_2026-12-31.md`, `M2B_D12.json`, and `M2B_D3.json`.
**No further action is authorized.** Do not generate M2b labels, start M3, or open another
Option H cycle without explicit owner re-approval.
