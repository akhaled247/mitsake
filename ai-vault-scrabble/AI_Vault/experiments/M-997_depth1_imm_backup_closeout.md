# M-997 closeout: depth-1 pessimistic immediate-backup local held-out screen

**Disposition:** **NO ADVANCE / SCOPED REVERT** — effect and cost gates failed; M-997-owned implementation and harness removed. Depth-2 `imm_backup` / `depth2_objective=imm_backup` machinery retained.

## Hypothesis

At depth 1, evaluating root trials with an opt-in pessimistic immediate-backup response model (`imm_backup_trial_value` / `imm_backup_response_value`) improves chosen actions on a held-out opponent-rack proxy versus the control (score minus best-score reply plus leave), without unacceptable root-decision wall cost, at frozen **6×4** trial budget.

Preregistration: `experiments/M-997_depth1_imm_backup_local_screen_preregistration.md`.

## Registered gates (prospective)

**Correctness:** legacy repeatability with flag off; treatment repeatability at fixed seed with flag on.

**Effect (proxy):** held-out mean paired backup-value gain **≥ +2.0** points/action and position-bootstrap 95% CI lower **> 0**; treatment changes chosen action on **≥ 4 / 12** positions.

**Cost:** geometric-mean root-decision wall ratio (treatment/control) **≤ 2.5**; worst single-position ratio **≤ 4.0**.

## Exact screen evidence

- **Court:** 12 fresh fixture positions (seeds 99710007–99710117); depth-1 **6×4**; held-out **32** opponent racks per position, disjoint from search samples. **No** Macondo, **no** official games, **no** strength claim or default change.
- **Correctness:** legacy and treatment deterministic at fixed seed; root opponent-rack sample digests matched on all **12** positions.
- **Effect:** held-out mean backup-value Δ (treatment − control) **−0.50** points/action; position-bootstrap 95% CI **[−1.49, 0.00]**; action changed **1/12** (required **≥ 4**).
- **Cost:** root decision wall geometric-mean ratio **5.47** (required **≤ 2.5**); worst ratio **11.20** (required **≤ 4.0**).
- **Pre-screen checks:** focused M-997 selector Rust **4 passed**; pytest selector **7 passed**; final harness/native tests **12 passed**. Screen runtime ~**63 s**.

All preregistered effect/cost gates **failed**. Correctness gates **passed**.

## Limits

- Twelve locally generated positions and held-out immediate-backup value are a **development proxy**, not Macondo win rate, spread, or promotion evidence.
- M-996 seed block **20301075–20301094** and captured M-996 states were not used as inputs (per preregistration).
- Fixture seeds **9971xxxx** were not added to the official benchmark registry.

## Rollback scope

Removed only M-997 cycle-owned code: `depth1_trial_eval` selector and depth-1 treatment branch; diagnostic PyO3 exports; `m997_depth1_trial_eval_tests`; Python runner/tests; bridge/agent wiring for depth-1 immediate backup. Preserved pre-existing depth-2 `imm_backup` machinery and unrelated dirty engine work.

## Artifacts

- Profile (retained): `experiments/M-997_profile.json`, `experiments/M-997_profile.md`
- Preregistration: `experiments/M-997_depth1_imm_backup_local_screen_preregistration.md`
- Closeout (this file): `experiments/M-997_depth1_imm_backup_closeout.md`