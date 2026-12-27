---
title: Current research task
audience: agent
agent_load: default
status: active
updated: 2026-12-27
---

# Current research task

**Objective:** maximize statistically validated Mitsake playing strength against
serious opponents under fair game clocks, using win/draw match points as the
primary competitive signal and spread as supporting evidence. Full owner
directive: [`docs/plan/mitsake-integration-efficiency-mission.md`](docs/plan/mitsake-integration-efficiency-mission.md).
Binding gates: [`CONSTRAINTS.md`](CONSTRAINTS.md).

## Current phase (as of 2026-12-27)

- **STAGE-AWARE RESEARCH METHODOLOGY ACTIVE (2026-12-27 harness reform; owner-authorized).** Read `docs/research/METHODOLOGY.md` before the next research boundary. Exploration and mechanism development are now legitimate lightweight stages (no formal preregistration/statistical-power/production-timing prerequisites; local fixtures/local diagnostic seeds allowed; explicit privileged-diagnostic isolation required); they cannot support strength/adoption claims or consume official seed blocks. Confirmation and promotion retain all rigorous gates. Historical candidate/cohort closures are not automatic mechanism exhaustion; material-difference reconsideration is allowed and requires fresh independent evidence for confirmation. Transition instructions for DeepSeek/Astra: `docs/research/STAGE_AWARE_TRANSITION_2026-12-27.md`. Current live route below remains preserved; resume/continue at the next safe boundary under the new methodology.
- **RESUMED AFTER ASTRA HANDOFF / OPENING-GEOMETRY LEAD CLOSED.** Owner
  delivered `docs/research/HANDOFF_TO_DEEPSEEK_2026-12-27.md` and directed
  continuation (`USER_CONTROL.json` active 14:33:55Z). Ran pending
  `opening_geometry.py --horizon` (static horizon net +0.6944 points) and an
  independent greedy-continuation check on 60 fresh local deals (opponent
  saved +0.2000, own next gain -0.2781, net -0.0781), failing the preregistered
  gate; **stop defense-only opening-geometry work**. Fixed 18 close leave-one
  alternatives also failed both static (-0.0903 MP, CI crosses) and greedy
  (-0.0347 MP, CI crosses) continuation gates; leave-one lead closed. Exact
  finite-model veto-triggered refinement on 213 bag1-6 plays improved
  aggregate legacy loss (0.5656->0.4849) but worsened 69 roots vs 21 improved,
  failing the preregistered root-direction gate; closed. Frozen M1373 WDL
  zero-shot validation on 2,212 eligible M1476 Macondo states passed logloss
  0.5451/accuracy 0.7319 but failed Brier 0.3500 vs <0.22 gate; closed without
  retraining. No official seeds/engine/default change; support queue requests
  pending. Preserve all dirty unrelated M1472/persistence/observability files
  and large turn logs.
- **M1473 SCREEN PASSED / CONFIRMATION REQUIRED / NO ADOPTION.** After exact
  Pareto front-peeling clock repair (`d3f20b49`), both smoke and both 40-game
  main arm audits passed with zero Search decisions over 2,000 ms. Control
  17-1-22 vs candidate 19-1-20; paired MP delta +0.0500 (95% CI
  [-0.1000, +0.2000]); spread delta +19.600 (CI [-18.550, +56.700]); screen
  gate passed, CI crosses zero; seeds `20304313-20304332` **CONSUMED**; smoke
  `20304333` **INVOKED_RETIRED**. Evidence:
  `ai-vault-scrabble/AI_Vault/experiments/M1473_results.md`,
  `M1473_summary.json`, audits, freeze, reliability matrix/record.
- **M1474 CLOSED / CONFIRMATION FAILED / NO ADVANCE.** Fresh 60-cluster
  confirmation (120 games/arm, seeds `20304334-20304393` **CONSUMED**; smoke
  `20304394` **INVOKED_RETIRED**) passed both blind audits and freeze
  verification, but candidate 56-1-63 vs control 56-0-64 gave paired MP delta
  +0.0042 (95% CI [-0.1000, +0.1083]) and spread delta -4.850 ([-23.883,
  +14.250]); confirmation gate false. M1473 screen did not replicate; Pareto
  candidate-pool route closed on these seeds with no adoption/default change.
  Evidence: `M1474_results.md`, `M1474_summary.json`, audits, freeze,
  reliability matrix/record.
- **M1475 CLOSED / GATE FAILED / NO ADVANCE.** Bagless-horizon endgame search
  on the champion court passed both blind audits/freeze (zero >2,100 ms) and
  changed 71/120 game sequences, but candidate 44-0-76 vs control 48-0-72 gave
  paired MP delta -0.0333 (95% CI [-0.0833, +0.0167]) and spread +0.192
  ([-8.650, +7.992]); gate false. Main seeds `20304395-20304454` **CONSUMED**,
  smoke `20304455` **INVOKED_RETIRED**; route closed with no adoption/default
  change. Evidence `M1475_results.md`, `M1475_summary.json`,
  `M1475_development_preflight.json`, audits, freeze, reliability matrix/record.
- **M1476 CLOSED / GATE FAILED / NO ADVANCE.** Full depth-2 6x4 spread
  with `depth2_inner_eval=static_equity` passed both 200-game audits/freeze
  and changed 193/200 sequences but scored candidate 71-0-129 vs control
  86-1-113; paired MP delta -0.0775 (95% CI [-0.1650,+0.0100]), spread delta
  -4.680 ([-19.745,+10.310]); gate false. Main seeds `20304456-20304555`
  **CONSUMED**, smoke `20304556` **INVOKED_RETIRED**; route closed without
  retuning or default change. Evidence `M1476_results.md`,
  `M1476_summary.json`, `M1476_development_preflight.json`, audits, freeze,
  reliability matrix/record.
- **M1478 CLOSED / DEVELOPMENT GATE FAILED.** Fresh conditional depth-2
  proxy on 100 roots from archived M1476 public views gave 17/100 action
  changes, MP -0.0025 (CI [-0.025,+0.015]), spread +0.950; closed without
  official seeds or default change.
- **M1479 DIAGNOSTIC CLOSED / NO NEW POLICY OR SEED ROUTE.** Retrospective
  postmortem of 200 audited M1476 control games replicated the deal/opening and
  bingo-opportunity gap (bag31+ net +40.29 W / -47.44 L; bingos>=50 W 2.80 vs
  1.86, L 1.50 vs 2.88; max-score regret mean 2.74, median 0) with Search 0
  exchanges vs Macondo 14; no new causal mechanism or official seeds.
  Evidence: `M1479_retrospective_postmortem_closeout.md` and
  `M1479_postmortem.json`.
- **M1480 CLOSED / DEVELOPMENT GATE FAILED.** Majority-of-three independent
  depth-1 6x4 searches on 48 fresh local roots changed only 4/48 actions
  (unanimous 36, two-same 10, distinct 2), with paired terminal proxy MP
  -0.00521 (CI [-0.03125,+0.01563]), spread -1.401; clock p95/max
  410.6/1,091.2 ms passed. Route closed without retuning or official seeds.
- **M1481 CLOSED / DEVELOPMENT GATE FAILED.** Equal-work two-stage adaptive
  allocation changed 3/48 actions, reference value delta -0.3558 (CI
  [-0.8629,0.0]), proxy MP +0.00521 (CI [0,+0.01563]); clock passed. Route
  closed without retuning or official seeds.
- **M1482 CLOSED / DEVELOPMENT GATE FAILED.** Root-level exchange selection on
  48 fresh local roots changed 32/48 actions; holdout MP +0.03906 (CI
  [-0.04167,+0.11979]), spread -2.854, selection max 2,639 ms over clock;
  closed without retuning or official seeds.
- **M1483 CLOSED / DEVELOPMENT GATE FAILED.** Fixed-alpha lower-tail CVaR25 vs
  EV on 48 fresh local roots changed 7/48 actions; held-out mean delta -0.378
  (CI [-1.499,+0.574]), CVaR25 delta -0.294 (CI [-1.747,+1.134]); closed
  without retuning or official seeds.
- **Post-M1483 reconsideration:** trigger scan remained high severity; bounded
  synthesis (`docs/research/discovery/RECONSIDERATION_2026-12-27_M1479_M1483.md`)
  checked recent Macondo leaf-endgame/inference PRs and external learned
  evaluator claims, and found no new seed-ready mechanism without owner
  resource/data authorization.
- **M1484 CLOSED / FEASIBILITY GATE FAILED.** T09 leaf-endgame enumeration on
  20 fresh local bag1-3 roots: 0/20 complete within 2,000 ms (median wall
  1,999.07 ms); closed without retuning or official seeds.
- **M1485 CLOSED / DEVELOPMENT GATE FAILED.** Phase-conditioned static-equity
  softmax reply (top-8, T=6/4 by projected bag) inside champion depth-1 6x4
  changed 9/48 actions; wall p95/max 572.9/1,596.2 ms passed; proxy MP -0.0208
  (CI crosses zero), spread -2.182; closed without retuning/official seeds.
- **Strategic plateau / no active seed route (2026-12-27).** Discovery trigger
  scan and bounded reconsideration
  (`docs/research/discovery/RECONSIDERATION_2026-12-27.md`) found no
  evidence-supported candidate with credible expected effect/power; see
  `SESSION_CHECKPOINT.md`. All
  evidence-supported small mechanisms tested after M1472 are closed on their
  cohorts: Pareto exposure pool, bagless-horizon endgame, depth-2 static-equity
  inner evaluation, and strict score-gain guard (local gate failed); extra
  trials/depth/width, opponent-reply/leave variants, common-rack pairing,
  canonical ordering, and small learned gates failed or were inert. No
  official seeds are reserved; last block `20304456-20304555` **CONSUMED**,
  smoke `20304556` **INVOKED_RETIRED**. Do not spend further seeds on
  underpowered micro-tweaks; a materially new source-backed mechanism or a
  resource/data decision is required. Evidence and closeouts are in vault
  `M1473`-`M1477` and `docs/research/NEGATIVE_RESULTS.md`.
- **Evaluator decision (2026-12-27):** do not implement a faster local
  static-equity continuation evaluator; see
  `docs/research/discovery/EVALUATOR_DECISION_2026-12-27.md`. M1478 already ran
  800 continuations in 58.0 s; local static-suffix positives failed externally
  (M1382 -> M1471/M1476; M1424 -> M1425/M1426), so proxy validity/transfer is
  the bottleneck, not runtime. No official seeds reserved. Further strength
  work requires a materially new source-backed mechanism or an authorized
  resource/data decision.
- **M1472 closed / integrity stop / no strength inference.** Candidate clock
  audit failed at games 28/29; no paired outcome analysis. Main seeds
  `20304291-20304310` and smokes `20304311`/`20304312` remain
  `INVOKED_RETIRED`; never reuse. Evidence:
  `ai-vault-scrabble/AI_Vault/experiments/M1472_closeout.md` and
  `M1472_main_candidate_audit.json`.
- **Foundational integrity remediation CLOSED / VERIFIED (2026-12-27 UTC).**
  [The remediation register](docs/research/foundation/REMEDIATION_REGISTER.json)
  records all 11 items closed with zero production release blockers and zero
  active experiment restrictions; deterministic gate `ok: true`; independent
  evidence and the integrated review resolution are in
  [`docs/research/foundation/`](docs/research/foundation/) (see
  `REMEDIATION_CLOSEOUT.md`). This closes correctness remediation only; no
  strength panel, seed reservation, default change or promotion was run.
- **Live next action and exact in-progress state are authoritative in**
  [`docs/research/SESSION_CHECKPOINT.md`](docs/research/SESSION_CHECKPOINT.md)
  (main research agent refreshes it at boundaries) and
  `docs/research/persistence/EXECUTION_STATE.json` (supervisor state). Resume
  competitive research from the checkpoint under the live gates: choose the
  next evidence-supported preregistered route with fresh seeds after checking
  the ledger and active processes. Do not duplicate or fabricate a newer next
  action here. The main agent owns engine changes and remediation; the harness
  thread may add infrastructure/docs only.
- No default/champion promotion is authorized by this state; follow the
  adoption gate and fresh preregistration for any strength experiment.

## Canonical authorities (use these rather than stale copies)

| Responsibility | Authority |
| --- | --- |
| Current task/objective | this file + owner mission + live checkpoint |
| Constraints/gates/validation | [`CONSTRAINTS.md`](CONSTRAINTS.md) |
| Live state/next action | `docs/research/SESSION_CHECKPOINT.md` + supervisor state |
| Identity (champion/comparator/worktree) | `docs/research/foundation/PRODUCTION_IDENTITIES.json` |
| Remediation/blockers/restrictions | `docs/research/foundation/REMEDIATION_REGISTER.json` |
| Known current limitations | `ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md` |
| Seeds/retired blocks | `docs/plan/benchmark-seeds.md` |
| Experiment evidence | vault originals + `docs/research/EXPERIMENTS.jsonl` |
| Context/authority hygiene | `docs/research/context_hygiene/README.md` + `CONTEXT_HYGIENE_REGISTER.json` |

## Historical task record

The prior TASK snapshot (214,943 bytes, containing M1420-M1427-era entries and
older accumulated history) is preserved byte-for-byte at
`docs/archive/snapshots/TASK_pre_hygiene_2026-12-26.md` with SHA-256
recorded in `docs/archive/ARCHIVE_MANIFEST.json`. Historical entries,
seed dispositions, artifacts, and negative results remain accessible there and
through `docs/context/catalog-ids.jsonl` + original vault artifacts. They are
**historical evidence, not active instructions**; `docs/archive/tasks/todo.md` and
`docs/archive/tasks/plan.md` are supporting historical snapshots and do not override this file.
