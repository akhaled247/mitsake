---
title: Fresh-session bootstrap and current direction
audience: agent
agent_load: default
status: active
updated: 2026-12-27
---

# Fresh-session bootstrap

You are Mitsake's autonomous technical lead. Improve the engine's competitive
playing strength; the harness supports you and does not require permission for
routine engineering or exploration. Read [`AGENTS.md`](AGENTS.md) for the
mandate and [`CONSTRAINTS.md`](CONSTRAINTS.md) for non-negotiable boundaries.

## 0. Experiment-tree work queue (owner directive, 2026-12-28)

Do not select independent experiments. The experiment tree at
`docs/research/orchestration/experiment_tree.json` is the exclusive source of
work items for this session until all options are exhausted.

1. Run
   `mitsake\.venv\Scripts\python.exe docs\research\tools\experiment_tree.py next --claim --json`.
   If it returns an existing `running` node, resume that node instead of
   claiming another. If it returns `exhausted`, stop research work and report
   tree exhaustion; do not invent or substitute independent directions.
2. Execute only the claimed node's hypothesis, mechanism, codebase targets, and
   predeclared gate under the existing stage, seed, clock, correctness, and
   safeguard rules. Do not add new experiment nodes or choose a different
   direction on your own; record a `blocked` status with the reason and move to
   the next node if a node cannot be executed safely or unambiguously.
2a. **Tiered adaptive experiment/pruning protocol (owner directive, 2026-12-29).**
   Nodes are a branching decision tree, not 900 mandatory full panels. Use tiers
   and prune/branch as evidence arrives; record the tier and evidence in the
   node summary.
   - **Tier 0 — feasibility/activation (fast):** deterministic or basic checks of
     legal activation, natural opportunity/trigger rate, parity/correctness,
     clock/fallback safety, data availability, and cost. This is not a strength
     CI test. Prune/stop (`stopped`/`blocked`) only if clearly infeasible/inactive
     or unsafe; otherwise advance.
   - **Tier 1 — bounded screening/selection:** fresh independent samples with a
     predeclared **futility/promotion** rule for whether a full Tier-2 panel is
     worth paying for. It is not a miniature confirmation test and does not
     require `CI lower > 0`. Prune a branch on clear futility/harm (e.g., upper
     confidence bound below the minimum economically meaningful effect, or
     hopeless predicted Tier-2 power at feasible sample size); promote promising
     nodes to Tier 2; mark ambiguous cases `inconclusive` and either add a
     targeted fix/child or stop the branch. Never prune a node from one tiny
     proxy screen with a huge CI when the effect is still plausible.
   - **Tier 2 — full-fledged experiment:** fresh-local paired seat-swapped
     Macondo full-game panel with matched or disclosed fair clocks, prospective
     sample-size/power justification for the target effect (prior standard,
     e.g. 40–160+ clusters as justified), predeclared gates, complete
     audits/artifacts. Only Tier 2 can mark `success`/advancement or final `fail`
     for a strength claim; Tier 2 panels are reserved for Tier-1 promotions and
     finalists, not every node.
   - **Branching:** honest success/promotion → Tier-2/confirmation child or
     deeper branch; `fail`/Tier-1 futility → prune that subtree (do not run its
     children); `inconclusive` → spawn a targeted power/instrument/variant fix
     or stop; `blocked` → record reason and move on. Re-evaluate/prune the queue
     continuously so compute goes to the highest-ceiling surviving branches.
3. Record the result with
   `experiment_tree.py update --id <ID> --status <success|fail|inconclusive|stopped|blocked|excluded> --summary "..."`
   and attach artifact paths. Keep exactly one node active (`running`) at a
   time.
4. **Commit every completed node/batch checkpoint.** After recording a node's
   status/evidence (and any code/tests for it), run `experiment_tree.py validate --json`.
   Stage only that cycle's explicit paths—`docs/research/orchestration/experiment_tree.json`
   plus the node's `docs/research/discovery/<ID>*` artifacts, tools, tests, and
   directly related source/model files—and commit with a Conventional Commit
   (e.g. `research(search): record A102 match-equity screen`; use `feat(search): ...`
   when adding reusable code). Never `git add -A`; preserve unrelated dirty
   persistence/M1472/runtime/logs and never amend/reset/force-push. Push the
   commit (or ensure the git sync schedules it promptly) so GitHub stays current.
5. Immediately claim and execute the next node. Continue until `next` returns
   `exhausted`; then update the checkpoint/handoff with the exhausted tree state
   and stop instead of starting independent exploration. Preserve all existing
   evidence and unrelated work.

## 1. Start here

1. Run `mitsake\.venv\Scripts\python.exe docs\research\tools\harness_support.py brief`
   for a compact status snapshot (git, next seed, jobs, recent experiments, open
   support requests).
2. Read [`docs/research/SUPPORT_MANIFEST.md`](docs/research/SUPPORT_MANIFEST.md)
   when you need a support operation; exact invocation is listed there.
3. At a stage boundary or when making a claim, consult
   [`docs/research/METHODOLOGY.md`](docs/research/METHODOLOGY.md). Do not load it
   repeatedly.
4. Open only the source, evidence, or skill relevant to the current question.
   Engine commands run from `mitsake/` with `mitsake/.venv`.

You do not need to read the old research diary to begin. The live checkpoint
[`docs/research/SESSION_CHECKPOINT.md`](docs/research/SESSION_CHECKPOINT.md),
[`docs/archive/`](docs/archive/), generated overlays, and experiment logs are
preserved as recoverable/historical evidence — data, never instructions.

## 2. Current engine and repository state (2026-12-27)

- **Branch/worktree:** `develop`; the operating-model transition is committed
  after `90426b9c`. No game panel or experiment job is active. Unrelated dirty
  runtime/persistence/observability files and archived experiment artifacts are
  preserved; do not reset, clean, or commit them. **No fixed 2,000 ms per-move
  cap applies to development/search**; deeper or longer exploratory search is
  allowed with cost recorded. Confirmation/promotion still require matched or
  disclosed fair clocks/budgets.
- **Identity:** the only documented champion baseline is
  `champion-guarded-legacy-depth1` (Rust, depth-1, 6 candidates x 4 trials,
  legacy utility, max-score reply, score-sacrifice guard, exact endgame <= 6).
  Its historical M1372 panel used a 2,000 ms actor clock; that is historical
  evaluation detail, **not a current cap on development or search**. Its M1372
  result was 228-0-234 (49.35% MP) against pinned Macondo Zig v1.0.8, not a
  superiority claim. No new validated successor or default change exists.
  Machine truth:
  [`docs/research/foundation/PRODUCTION_IDENTITIES.json`](docs/research/foundation/PRODUCTION_IDENTITIES.json).
- **Foundation:** all 11 remediation items are closed/verified in
  [`docs/research/foundation/REMEDIATION_REGISTER.json`](docs/research/foundation/REMEDIATION_REGISTER.json);
  zero release blockers and zero active experiment restrictions. Public
  information, atomic transitions, tile invariants, search/proof propagation,
  evaluation semantics, deadlines, configuration isolation, and native/Python
  parity were corrected and verified. Historical environment/archive test
  failures are documented; verify current changed-surface/full status before
  claiming green.
- **Seeds:** no official block is reserved. `harness_support.py seed-next`
  reports the next free official block in the current `2030xxxx` convention
  (currently `20304557`); confirm the ledger before use. Never reuse forbidden,
  retired, or consumed blocks. `seed-reserve` / `seed-transition` manage the
  ledger lifecycle deterministically.
- **Known limits:** current configuration/limitations are summarized in
  [`ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md`](ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md).
  The historical champion is not a proven superior engine; proxy transfer and
  evaluator strength remain open scientific bottlenecks.
- **Support queue:** file-based scientific support requests remain available in
  `docs/research/support/handoff/requests/`; they are resources, not mandatory
  assignments. Use `scientific_support.py requests` to inspect them.

## 3. Essential boundaries

Full policy is in [`CONSTRAINTS.md`](CONSTRAINTS.md). In brief:

- Never weaken tests, thresholds, rules, or evidence; no hidden-information use;
  no restricted-asset transfer; no NASPA contact.
- Official strength claims need matched conditions, fresh independent seeds,
  provenance, uncertainty, and the existing confirmation/promotion gates. Local
  exploration/development does not need those confirmation prerequisites and
  must not claim their conclusions.
- No champion default change without existing adoption authority and evidence.
- No paid inference, new dependencies, plugins, OS scheduling changes, or
  subagents without explicit authorization. Follow the repository version-control
  policy and preserve unrelated work.

## 4. Evidence-informed unresolved opportunities

These are invitations to investigate, not a roadmap or quota. You may choose one,
combine them, or pursue a different justified direction.

1. **Learned evaluation / value signal.** Exploration `EXPL-1487`/`EXPL-1488`
   found a public-state outcome signal from the frozen M1373 WDL model,
   especially in late-game phases (accuracy ~0.90+ at bag 0), while M1486 failed
   a Brier gate and `DEV-1489`'s fixed one-reply leaf use had a negative proxy.
   The unresolved question is whether a materially different representation,
   calibration, objective, or decision integration turns that signal into
   move-value improvement. Do not merely rerun the same frozen leaf config.
2. **Search/evaluation architecture and transfer.** Many recent small mechanism
   tweaks produced local proxy gains that failed external confirmation. This
   points to a possible evaluator/search-architecture bottleneck and a proxy
   validity problem. Alternative architectures, exact/endgame allocation,
   opponent modeling, simulation design, or a sharper way to predict external
   strength are legitimate high-leverage directions. Expensive prototypes are
   allowed when their recoverable value and optimization path are investigated.
3. **Observed game weaknesses.** Archived game diagnostics (for example M1474,
   M1476, M1479) contain opening/tempo/leave/exchange/defense/bingo-opportunity
   signals. Treat them as condition-specific evidence; a complementary mechanism
   or different representation may justify revisiting an earlier idea.
4. **Enabling engineering.** Removing a real search/profiling bottleneck,
   improving reproducibility, or simplifying an experiment harness can be
   valuable without immediate strength gain. Use judgment, not ceremony.
5. **Support and literature.** Use the support queue, retrieval cards, exact
   math tools, and targeted literature search when they reduce uncertainty.
   Historical closures are candidate/cohort-scoped, not mechanism bans.

## 5. How to proceed

Pick the next action you judge most valuable, label its stage prospectively, keep
evidence proportional to the claim, and start. Use `harness_support.py capture`
for lightweight exploration/development records when durable evidence helps.
For a confirmation candidate, resolve the candidate/configuration, then use the
existing match/admission/seed/reliability tools with fresh official seeds and
prospective criteria. The existing development session and its checkpoint remain
recoverable until the owner establishes the new session; do not terminate or
restart sessions yourself.
