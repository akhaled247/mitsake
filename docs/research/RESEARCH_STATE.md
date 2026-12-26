> **Derived/historical overlay (snapshot 2026-12-25; do not treat as current state).** Current live state/next action: `docs/research/SESSION_CHECKPOINT.md` and `TASK.md`; authoritative evidence: vault originals + `docs/research/EXPERIMENTS.jsonl`. This file is preserved as a point-in-time derived summary and does not override originals or later results (through M1472+).

# Research state (overlay)

Protocol installed: 2026-12-25 by side session `ses_d4f64a12effeZo9Hd3fPmpVCQD`.
No engine source, seeds, defaults, or formal evidence were changed. Changes are
left uncommitted so the main session's active HEAD and experiment accounting are
not disturbed; the main session may include them in a scoped commit at its next
safe boundary. Directive queued to main session `ses_d4ffcf811ffexxDHtXQbn6hjwu`
as inbox message `msg_2b0a693f6001mAIOZSLsBZ2Nbf` (`delivery: steer`, `resume:false`).

## Objective

Maximize statistically validated Mitsake playing strength against strong fixed
reference engines under fair, clearly defined computational budgets. Primary
competitive signal is game wins/draws (match points); spread and efficiency are
supporting evidence. Throughput/depth/evaluation proxies count only when they
transfer to decision strength.

## Canonical live state (authoritative; do not duplicate here)

- Route/constraints: `TASK.md`, `CONSTRAINTS.md`, `AGENTS.md`.
- Active handoff/state: `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`
  (`AGENT_LOAD_RULES.md`, current checkpoint).
- Baseline/registry: `ai-vault-scrabble/AI_Vault/BASELINE_RESULTS.md`,
  `CHAMPION_REGISTRY.md`, `EXPERIMENT_REGISTRY.md`, `RESEARCH_LOG.md`.
- Seeds: `docs/plan/benchmark-seeds.md` (never reuse retired/consumed blocks).

## Best validated result

This overlay makes no new strength claim. Read the latest independently audited
closeout in the vault and `CHAMPION_REGISTRY.md`; the latest handoff (2026-12-25)
reports the current champion's M1372 Macondo panel (462 games, 228 wins, 234
losses, 49.35% MP, +14.25 mean spread) missed the registered superiority gate.
Verify current artifacts before acting.

## Context and allowance operations (installed 2026-12-25)

- Policy skill: `.opencode/skills/continuous-context-management/SKILL.md`
  (load only at phase boundaries, thresholds, degradation, compaction/recovery,
  model change, allowance review, checkpoint preparation).
- Verified mechanisms: `docs/research/OPENCODE_CONTEXT_MECHANISMS.md`
  (OpenCode v2.6.7; model 1M context / 384k max output / 850k auto-compaction
  trigger / 150k reserve; token/cache semantics; Go allowance meters).
- Deterministic local dashboard:
  `mitsake/.venv/Scripts/python.exe docs/research/context_dashboard.py --record`
  updates `CONTEXT_STATE.md` / appends `CONTEXT_METRICS.jsonl`. It uses the local
  OpenCode API + read-only SQLite; no LLM or external network.
- Resumable checkpoint: `docs/research/SESSION_CHECKPOINT.md`; refresh it at
  phase boundaries and before any compaction/transition. Do not reset sessions on
  a fixed schedule or for cache rate alone; never enable paid fallback.
- First measured snapshot (main session): ~76% context utilization, ~99.62%
  session weighted cache hit, Go meters rolling 4% / weekly 1% / monthly 0%,
  no compaction yet — see `CONTEXT_STATE.md` for live values.

## Reliability and adversarial verification (installed 2026-12-26)

- Policy skill: `.opencode/skills/deepseek-research-reliability/SKILL.md`
  (load for consequential experiments, material implementation, tests/math,
  correctness failures, review/acceptance, infra changes, drift/recovery).
- Evidence and audits: `docs/research/reliability/DEEPSEEK_EVIDENCE_REGISTER.md`,
  `MODULATOR_COMPATIBILITY.md`, `TESTING_TOOLING.md`.
- Deterministic tools: `docs/research/reliability/reliability_gate.py`,
  `mutation_probe.py`, `score_reliability_benchmark.py`, templates, self-test
  evidence. Modulator audited but **not installed/activated** (needs explicit
  authorization; Node v22.17 < required >=22.19; OpenCode 2.x lacks automatic
  isolated review; profiles/routes not OpenCode Go). No paid inference enabled.
- Reference evidence summary: DeepSeek model card shows competitive terminal
  coding but lower scientific terminal/research-math scores; independent Bito
  eval shows tracing strength but implementation/self-audit gaps; Workhorses
  preprint (not peer reviewed, non-OpenCode routes) reports guidance + shared
  fresh-context review gains. Treat as risk hypotheses, not rates.

## Persistent execution (installed 2026-12-26)

- Policy skill: `.opencode/skills/persistent-research-execution/SKILL.md`.
- Diagnosis: native goal paused because OpenCode server restarted while active
  (`rounds 0/50`), then normal turn completion left session idle; another goal
  paused on free usage limit. Native `/goal` handles same-process continuation
  (50 rounds/3 stalls/30min wait cap) but explicitly pauses on server restart;
  `goal resume` command verified via session command API.
- Deterministic supervisor: `docs/research/persistence/supervisor.py` (dry-run
  default, `--act` required; checks user control/active/inbox/jobs/quota/goal;
  lock/dedupe/backoff/circuit breaker). Mock tests pass (no real model calls).
  Live read-only status reports main `RECOVERING` / `resume_native_goal`.
- Plugin audit: no continuation plugin installed; legacy goal/loop/openloop/
  autoresearch rejected as redundant; auto-resume/watchdog documented as optional
  future complements. No executable plugin installed.
- **ACTIVATED 2026-12-26:** native goal resumed via `/goal resume` (active,
  rounds 1/50, same DeepSeek High); persistence directive delivered; Windows
  scheduled task `\Mitsake-Research-Persistence` runs `scheduled_tick.cmd` every
  minute + at logon (non-admin Interactive user, verified exit 0, no secrets in
  args); wrapper invokes `supervisor.py --act --resume-goal --allow-goal-resume
  --renew-goal-limits --ensure-service` and hourly `operations_report.py`.
  Live telemetry in `docs/research/persistence/EXECUTION_*`, `scheduler.log`,
  `OPERATIONS_SUMMARY.md`; pause/resume/disable/remove commands in
  `OS_PERSISTENCE.md`. Limitation: Interactive logon mode (waits for login after
  reboot); server-down ensure-service path implemented but not stress-tested live.

## Next actions

1. Main research thread adopts `.opencode/skills/scrabble-autonomous-research/SKILL.md`
   at its next safe experiment boundary, `continuous-context-management` when
   its trigger stages apply, and `deepseek-research-reliability` for consequential
   experiments/implementation/review; preserve in-flight work.
2. Load the matching skill(s) per the activation matrix only when relevant.
3. Continue the live route in `TASK.md` / `AGENT_CURRENT.md`; append structured
   records to `EXPERIMENTS.jsonl` for each newly closed experiment.
4. At the next safe boundary refresh `SESSION_CHECKPOINT.md` and run the context
   dashboard (main session was observed idle after 1 compaction on 2026-12-26;
   verify live state before acting).
5. Use `docs/research/reliability/` matrices/gates for material work; collect
   local reliability records/benchmark results instead of assuming frontier equivalence.
6. Periodic strategic synthesis should use evidence-ranked portfolio allocation,
   not endless local parameter tuning.

## 2026-12-25 late-session update
- In-flight: M1418 independent 60-cluster confirmation of M1417 top-12 depth-1 width vs Macondo go auto (seeds 20303484-20303543, smoke 20303544; row INVOKED_RETIRED; both arms launched).
- Closed M1413/M1414/M1415/M1416 records appended to EXPERIMENTS.jsonl.
- Next hypotheses if M1418 fails: equity_lead_floor confidence gate (existing native CLI option), candidate-pool variants, pre-endgame/inference explorations only with fresh evidence.
- Context checkpoint refreshed in SESSION_CHECKPOINT.md; measured context ~77%; auto-compaction at 850k.
