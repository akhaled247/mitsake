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

## Next actions

1. Main research thread adopts `.opencode/skills/scrabble-autonomous-research/SKILL.md`
   at its next safe experiment boundary and `continuous-context-management` when
   its trigger stages apply; preserve in-flight work.
2. Load the matching skill(s) per the activation matrix only when relevant.
3. Continue the live route in `TASK.md` / `AGENT_CURRENT.md`; append structured
   records to `EXPERIMENTS.jsonl` for each newly closed experiment.
4. At the next safe boundary refresh `SESSION_CHECKPOINT.md` and run the context
   dashboard before considering any compaction/maintenance (main context ~76%).
5. Periodic strategic synthesis should use evidence-ranked portfolio allocation,
   not endless local parameter tuning.

## 2026-12-25 late-session update
- In-flight: M1418 independent 60-cluster confirmation of M1417 top-12 depth-1 width vs Macondo go auto (seeds 20303484-20303543, smoke 20303544; row INVOKED_RETIRED; both arms launched).
- Closed M1413/M1414/M1415/M1416 records appended to EXPERIMENTS.jsonl.
- Next hypotheses if M1418 fails: equity_lead_floor confidence gate (existing native CLI option), candidate-pool variants, pre-endgame/inference explorations only with fresh evidence.
- Context checkpoint refreshed in SESSION_CHECKPOINT.md; measured context ~77%; auto-compaction at 850k.
