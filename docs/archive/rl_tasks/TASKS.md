# RL task breakdown

Tasks are proposed work items, not opened work in the repository's active ladder. Do not start panel-facing tasks until M-282 / EX-265 is disposed and the current owner/task routing permits this exploration. Offline preparation may be done only when it does not compete with active tests, builds, or panels.

## RL-001 — Research handoff and boundaries

**Goal:** Confirm the current active slice is closed and freeze the scope of the first learned-model hypothesis.  
**Depends on:** EX-265 disposition / owner routing.  
**Work:** Review current task state, exploration policy, current champion court, data-provenance constraints, and the relevant entries in `RESEARCH_INDEX.md`. Choose supervised evaluator first or explicitly justify starting with Q-learning. Record the research question and what evidence would stop the work.  
**Acceptance:** A short routing note identifies the chosen first model, active seed constraints, resource limits, promotion boundary, and prohibited data reuse. No code or model claims.

## RL-002 — Audit telemetry and training data

**Goal:** Decide whether existing artifacts can support any model training.  
**Depends on:** RL-001.  
**Work:** Inventory M-207, EX-263, EX-264, and subsequent eligible artifacts. Inspect schemas and verify one row represents an aligned legal decision/action and its known target. Count unique games, turns, seeds, target coverage, nulls, and public/hidden fields. Identify how game-level splits prevent leakage. Categorize artifacts as schema-only, trainable, validation-only, or barred from tuning/confirmation.  
**Acceptance:** Versioned data audit and schema description; explicit split plan; no fitted model and no reuse of EX-264 as a tuning or confirmation set. State plainly if current volume only supports smoke tests.

## RL-003 — Define target and feature contract

**Goal:** Define a learnable quantity that maps to useful move choice.  
**Depends on:** RL-002.  
**Work:** Specify legal-action feature representation and public-state inputs. Select one first target: teacher value/ranking or outcome-based spread/win probability. Document label generation, teacher version/search budget, outcome censoring, phase effects, missing values, and the distinction between immediate score and strategic value. Include own rack and public unseen-tile counts only where available; exclude opponent rack and future tile order.  
**Acceptance:** Frozen schema/target spec with examples, leakage checks, action identity handling, and a rationale for how model output will be consumed by search.

## RL-004 — Build reproducible offline data pipeline

**Goal:** Produce grouped, auditable train/validation/test examples without touching live choice.  
**Depends on:** RL-003.  
**Work:** Add a standalone exporter/loader and manifest. Group by complete game and seed before splitting. Save provenance, engine revision, lexicon, source artifact hashes, teacher/checkpoint version, split IDs, and preprocessing parameters. Add validation that rejects hidden fields and train/test game overlap.  
**Acceptance:** Deterministic repeatable export; schema and leakage tests; manifest reconstructs the dataset; no new dependencies unless separately reviewed; no live engine behavior changes.

## RL-005 — Establish heuristic and linear baselines

**Goal:** Test whether the features and labels contain signal before adding a neural net.  
**Depends on:** RL-004.  
**Work:** Compare current score-plus-leave/static equity and available search-teacher outputs. Fit a regularized linear model with fixed grouped splits and fixed seeds. Evaluate top-action agreement, pairwise ranking accuracy, teacher regret where available, value error/calibration where labels permit, and stratified game-phase performance.  
**Acceptance:** Results record includes baseline metrics, uncertainty or grouped variation, class/target balance, and limitations. A baseline report is produced even when no learning signal appears.

## RL-006 — Train a small supervised neural evaluator

**Goal:** Test a low-capacity learned model against the linear baseline.  
**Depends on:** RL-005 with adequate data and a frozen target.  
**Work:** Train a small MLP or equivalent compact network on the same splits and features. Fix hyperparameter search budget before viewing test results; tune only on validation data. Save code/config, seeds, model hash, training time, hardware, size, and inference timing. Run feature ablations for score, leave, and board exposure without changing the held-out set.  
**Acceptance:** Reproducible training artifact; evaluation on untouched grouped test games; comparison with linear/search baselines; no claim based only on training loss or teacher agreement. If data are inadequate, stop at a synthetic/schema smoke test and record the gap.

## RL-007 — Assess self-play and fitted-Q viability

**Goal:** Determine whether an RL path is technically and empirically justified.  
**Depends on:** RL-004 and a stable self-play runner; preferably RL-005/006.  
**Work:** Validate complete legal games, score/reward accounting, pass/exchange, bag refill, six-zero termination, and WESPA endgame adjustments. Specify state/action/reward and discount semantics. Train a linear fitted-Q baseline over legal candidate features using a fixed opponent pool. Separate collection seeds from evaluation seeds and freeze a held-out opponent/seed set. Track policy diversity and performance against the champion, frozen checkpoints, and weak baseline.  
**Acceptance:** Transition/reward audit passes; training is repeatable; evaluation manifests are disjoint; reports show learning curves and seed variation. Stop before neural Q if linear fitted Q is unstable, collapses to a degenerate policy, or has no signal beyond current baselines.

## RL-008 — Optional compact neural Q model

**Goal:** Test whether a small neural Q-function improves a viable fitted-Q baseline.  
**Depends on:** RL-007 meeting its acceptance criteria.  
**Work:** Use the exact same public-state/action contract and evaluation protocol as the linear Q baseline. Freeze architecture and training budget before held-out evaluation. Train against an opponent pool; checkpoint periodically and select checkpoints only using validation games.  
**Acceptance:** Held-out performance is repeatable across seeds/opponents, policy remains legal and non-degenerate, inference cost is measured, and benefits exceed the linear Q model at comparable data and compute. Otherwise record a stop decision.

## RL-009 — Integrate one promising model behind an opt-in flag

**Goal:** Measure whether an offline-promising model can improve the Rust search path.  
**Depends on:** RL-006 or RL-008; model frozen and reproducible.  
**Work:** Select exactly one use (candidate ranking or leaf value); implement default-off behind a narrow config. Preserve legal move generation and existing champion behavior. Add model/schema version checks, deterministic feature extraction/inference, safe fallback on load/shape errors, Python/Rust parity where relevant, and tests that deployed inputs contain no hidden rack. Profile opening/midgame/endgame inference and complete decision latency.  
**Acceptance:** Correctness/parity tests and release build pass; champion defaults unchanged; measured inference fits declared exploration budget; fallback path works; no model loading or inference behavior leaks into the default court.

## RL-010 — Preregister and run a fresh-seed exploration panel

**Goal:** Test strength and compute value under the approved exploration policy.  
**Depends on:** RL-009 and applicable quality gates.  
**Work:** Register fresh seeds before preregistration/code changes to panel settings. Freeze treatment and matched-compute control, checkpoint hash, architecture/config, budget, stop criteria, and analysis. Run a five-game screen serially, replay all completed games, and continue to a 20-game confirm only when justified and within the policy cap. Do not overlap timed tests/builds with panels.  
**Acceptance:** Complete preregistration and artifacts; actual compute/cap hits/model latency/opponent compute reported; confidence intervals and replay divergence included; no held-out tuning; explicit continue/stop disposition.

## RL-011 — Decide, archive, or route to promotion review

**Goal:** Close the model hypothesis cleanly.  
**Depends on:** RL-010, or a documented earlier stop.  
**Work:** Compare outcome and compute tradeoffs, record limitations and all consumed/retired seeds, archive model/config/data manifests, and update the active project routing only through its normal owner/task process. If exploration supports promotion, prepare a separate frozen-package proposal and register a fresh EX-182 confirm before looking at its outcomes.  
**Acceptance:** Final decision is proceed, revise, or stop with evidence; no champion default changes without adoption review; no rung claim without the official significant-win gate (mean spread >= +8 and 95% CI lower bound > 0).

## Cross-task resource and integrity checklist

- Never train or benchmark concurrently with timed pytest, Rust release builds, or Macondo panels.
- For idle-gap work, use bounded CPU/memory and record resource use; skip it if it could slow the active terminal's tests or alter timing.
- Keep training, validation, test, exploration-panel, and promotion seeds/sets distinct by whole game.
- Treat test labels and EX-264 observational outcomes as unavailable for tuning or confirmation.
- Use only legal moves and public information at inference; no oracle rack or future bag state.
- Keep learned features and model defaults off unless the separate adoption decision supports change.
- Report failed, partial, and stopped runs; never turn incomplete panels into strength estimates.
