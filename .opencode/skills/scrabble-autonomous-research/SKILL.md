---
name: scrabble-autonomous-research
description: >-
  Unified autonomous research protocol for Mitsake Scrabble strength work.
  Use at research-cycle boundaries for hypothesis generation and prioritization,
  experiment design, statistical acceptance, correctness and benchmark integrity,
  persistent research memory, strategic synthesis, and selective skill activation.
  Supplements root AGENTS.md, CONSTRAINTS.md, TASK.md, and AGENT_CURRENT.md; never
  overrides formal adoption, seed, or integrity gates.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-25"
---

# Scrabble autonomous research protocol

This is the single overarching research protocol for Mitsake. It integrates the
installed scientific, engineering, and performance skills into the existing
repo-local route. It replaces no existing route skill: use it **with**
`scrabble-autoresearch` (bounded cycle) plus the route-mandated domain skills.

## Authority and precedence

1. User instruction, `AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`,
   `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`, and `AGENT_LOAD_RULES.md`.
2. Existing route skills: `scrabble-autoresearch`, `search-diagnostics`,
   `engine-performance`, `match-experiment`, `engine-strength`,
   `opponent-analysis`, `champion-promotion`, `research-to-implementation`.
3. This protocol, `continuous-context-management` (load selectively for context/
   allowance/compaction/model-transition stages), then supporting
   scientific/engineering skills.
4. Never weaken gates, re-label diagnostic fields, delete/skip tests, reuse seeds,
   or change acceptance criteria after seeing results. If a third-party skill asks
   for human approval between routine experiments, a visual/server workflow, or a
   destructive git reset, use only its domain advice and keep the autonomous route.

## Research objective

Maximize **statistically validated playing strength** against strong fixed
reference engines under clearly defined, fair computational budgets. Treat
throughput, memory, search depth, and evaluation accuracy as secondary unless
they demonstrably transfer to playing strength. Reserve fresh seeds per
`docs/plan/benchmark-seeds.md`; never reuse `CONSUMED` / `INVOKED_RETIRED` /
`RETIRED` / forbidden blocks.

## Research loop (one bounded cycle)

1. **Inspect state.** Read `TASK.md`, `AGENT_CURRENT.md`, `CONSTRAINTS.md`,
   `git status`, current `RESEARCH_LOG.md`/vault entries, and the named checkpoint.
   Check `docs/research/RESEARCH_STATE.md` and `docs/research/EXPERIMENTS.jsonl`.
2. **Identify the most important unresolved limitation.** Use observed playing
   weaknesses, closed-experiment evidence, and current artifacts — not vibes.
3. **Generate competing, testable hypotheses.** Use `scientific-brainstorming`
   and/or `hypothesis-generation`; state mechanism, prediction, and what would
   falsify each. Keep independent alternatives.
4. **Prioritize.** Estimate impact on playing strength, feasibility, compute cost,
   uncertainty, and information value. Record the ranking in the hypothesis
   backlog; do not repeat closed ideas without fresh evidence.
5. **Select one promising experiment** (or a justified coupled package).
6. **Preregister before inference.** Define baseline, treatment, primary metric,
   controls, acceptance criteria, analysis method, stopping rule, and computational
   budget before observing outcomes. Use `experimental-design` and
   `statistical-power` as needed. Separate exploratory screens from confirmatory
   tests.
7. **Implement minimally and reversibly.** Isolate scope; preserve unrelated work;
   use `docs/context/README.md` / the active root policy for plan/code changes and
   work in the existing checkout; do not create another worktree/session unless
   an active route explicitly permits isolation. No engine source edits from side
   sessions.
8. **Run correctness checks** appropriate to the changed surface (or the
   route-required gate before retain/commit/promote). Treat correctness as a hard
   constraint, separate from optimization targets.
9. **Execute controlled simulations / measurements** within the registered budget.
   Keep raw outputs on disk; read targeted summaries. Preserve seeds, versions,
   hardware/worker conditions, and timing logs.
10. **Analyze effect sizes and uncertainty** with `statistical-analysis`: paired
    clusters/common random numbers where appropriate, confidence intervals,
    uncertainty quantification, and prespecified tests. Use Bayesian methods only
    where a prior/model is justified. Apply multiplicity guards and sequential
    stopping rules honestly.
11. **Decide accept / reject / inconclusive** against the preregistered criteria.
    Inconclusive is a real outcome; never convert it into a win.
12. **Record all findings including negative results.** Append structured record
    to `docs/research/EXPERIMENTS.jsonl`, update the relevant vault artifact /
    `RESEARCH_LOG.md` per route, and record lesson in `NEGATIVE_RESULTS.md` when
    applicable. Include artifact paths and exact seeds.
13. **Update hypothesis backlog and state** (`HYPOTHESES.md`, `RESEARCH_STATE.md`).
14. **Select the next experiment and continue autonomously.** Do not stop for
    approval unless genuinely blocked by missing permissions/capabilities or an
    owner-only decision.

## Statistical acceptance standards

Detailed checklist: `references/statistical-acceptance.md`.

Require, before any strength claim: fixed reference-engine versions/configs;
identical dictionary, rules, and evaluation conditions; comparable per-move
computational budgets; recorded seeds; paired simulations or common random
numbers where appropriate; balanced start positions and player assignments;
independent validation seeds; confidence intervals and effect sizes; explicit
sample-size rationale; multiplicity safeguards; sequential-testing control when
stopping adaptively; separation of exploratory vs confirmatory evidence;
benchmark-overfitting protection; and multiple opponents where practical.

Never declare a candidate stronger from a few wins or from a proxy metric alone.
Track win rate, score differential/spread, Elo where appropriate, computational
cost, and uncertainty. Use small exploratory runs to eliminate weak ideas, then
allocate larger budgets to promising candidates. Keep heuristic score-rate
screens separate from external playing-strength claims.

## Correctness and benchmark integrity

Maintain regression and differential tests covering: legal move generation,
word validation, tile accounting, scoring, blanks, exchanges/passes, game
termination, endgame scoring, state transitions, reproducibility, and search
correctness. Never improve a benchmark by weakening tests, changing rules,
leaking hidden validation information, exploiting scoring bugs, or silently
altering reference conditions. A faster incorrect engine is not an improvement.
Follow `CONSTRAINTS.md` route-required validation; the pre-existing baseline
failure exception applies only with its required named evidence.

## Persistent research memory

Use existing canonical memory first; do not duplicate it. The lightweight
overlay in `docs/research/` indexes the required functions:

| Function | Location |
| --- | --- |
| Current objectives, baseline, best validated result, next actions | `docs/research/RESEARCH_STATE.md` -> `TASK.md`, `AGENT_CURRENT.md`, `CURRENT_STATE.md`, `BASELINE_RESULTS.md` |
| Resumable compact checkpoint (refresh before compaction/transitions) | `docs/research/SESSION_CHECKPOINT.md` |
| Context/allowance dashboard | `docs/research/CONTEXT_STATE.md`, `CONTEXT_METRICS.jsonl`, `context_dashboard.py` |
| Reliability evidence, gates, matrices, failure log | `docs/research/reliability/` (`DEEPSEEK_EVIDENCE_REGISTER.md`, `RELIABILITY_RECORDS.md`, `reliability_gate.py`, `mutation_probe.py`, templates) |
| Persistent execution state/logs/controls | `docs/research/persistence/` (`supervisor.py`, `EXECUTION_STATE.json`, `EXECUTION_METRICS.jsonl`, `USER_CONTROL.json`, `TERMINATION_DIAGNOSIS.md`, `PERSISTENCE_PLUGIN_AUDIT.md`, `OS_PERSISTENCE.md`) |
| Prioritized hypotheses | `docs/research/HYPOTHESES.md` -> vault `HYPOTHESES.md`, `HYPOTHESIS_BACKLOG.md` |
| Structured experiment records | `docs/research/EXPERIMENTS.jsonl` (append-only JSONL) |
| Validated findings and uncertainty | `docs/research/RESULTS.md` -> vault `BASELINE_RESULTS.md`, `RESEARCH_LOG.md`, closed artifacts |
| Negative results and lessons | `docs/research/NEGATIVE_RESULTS.md` -> `RESEARCH_LOG.md` CLOSED entries, `ENGINEERING_LESSONS.md` |
| Strategic roadmap | `docs/research/RESEARCH_ROADMAP.md` -> vault `RESEARCH_ROADMAP.md`, roadmap/mission docs |
| Verified external literature | `docs/research/LITERATURE.md` -> vault `papers/`, `references/`, `RESEARCH_INDEX.md` |
| Installed skills and provenance | `docs/research/SKILLS_MANIFEST.md` |

Each experiment record must carry at least: experiment id, date, hypothesis,
mechanism/change, code revision, config, seeds (including fresh-seed block),
benchmark command, computational budget, primary/secondary metrics, uncertainty,
outcome, artifact path, and next action. Append; never overwrite old records.
Another agent must be able to resume from these artifacts without the chat log.

## Strategic research loop

Periodically (e.g., after every few closed experiments, or when the next move is
unclear) run a synthesis/critical-review pass using `statistical-analysis`,
`scientific-critical-thinking`, and `peer-review` (for protocols/results as
appropriate). Investigate:

- Why promising approaches succeeded or failed.
- Whether the current direction is saturating or repeating closed mechanisms.
- Whether changes interact constructively or destructively.
- Whether the loop is optimizing a proxy (throughput, local regret, WDL proxy,
  heuristic score-rate) instead of actual playing strength.
- Whether architectural changes could yield larger gains than tuning.
- Whether relevant published research suggests unexplored approaches (use
  `literature-review` / `paper-lookup`, record in `LITERATURE.md`).

Do not stay trapped in endless incremental parameter tuning. Allocate effort
across incremental improvements, medium-risk algorithmic changes, and higher-risk
architectural investigations according to evidence, expected information value,
and budget. Record the synthesis and next portfolio allocation in
`RESEARCH_ROADMAP.md` / `RESEARCH_STATE.md`.

## Scrabble-specific research backlog (candidate directions, not assumed defects)

Maintain an evidence-ranked backlog covering:

- Move generation and candidate selection.
- Rack leave valuation.
- Static equity estimation.
- Dynamic position evaluation.
- Board openness and defensive play.
- Tile tracking and opponent rack inference.
- Opponent move modeling.
- Monte Carlo simulation quality.
- Variance reduction.
- Adaptive simulation allocation.
- Imperfect-information search.
- Pre-endgame strategy.
- Exact and approximate endgame solving.
- Win-probability calibration.
- Score-distribution modeling.
- Risk-sensitive decisions.
- Time-management policies.
- Learned evaluation functions.
- Self-play and reinforcement learning.
- Search/evaluation integration.
- CPU-efficient and memory-efficient algorithms.

Prioritize directions from actual evidence and measured weaknesses. Use the
domain skill `scrabble-search-and-opponent-modeling` for established search /
inference methods and pitfalls.

## Activation matrix (selective, not every skill every turn)

Load via the `skill` tool when its stage is active. Do not paste full skill bodies
into the prompt otherwise.

| Stage | Load / use |
| --- | --- |
| Cycle routing, bounded loop, state preflight | repo skill `scrabble-autoresearch` (+ this protocol) |
| Research direction / competing hypotheses | `scientific-brainstorming`, `hypothesis-generation` |
| Priority / portfolio / strategic synthesis | `scientific-brainstorming`, `scientific-critical-thinking`, `peer-review` |
| Experiment design, sample size, sequential stopping | `experimental-design`, `statistical-power` |
| Search / opponent-model / domain mechanism | `scrabble-search-and-opponent-modeling` |
| Implementation plan / code changes | `research-to-implementation`; `deepseek-research-reliability` for tests/verification |
| Correctness failure / bug | `systematic-debugging` |
| Profiling / performance bottleneck | `rust-performance`, `performance-optimization`, `search-diagnostics` |
| Experimental evaluation / effect sizes / uncertainty | `statistical-analysis`, `exploratory-data-analysis` |
| External evidence / literature | `literature-review`, `paper-lookup` |
| Self-review / fresh-context review | `deepseek-research-reliability` + `systematic-debugging`; follow root `AGENTS.md` (no spawned sessions) |
| Retain / close / claim / promote | `deepseek-research-reliability` + `champion-promotion`, `engine-strength`, `match-experiment` |
| Context thresholds, degradation, compaction, recovery, model change, allowance review | `continuous-context-management` (load only at those stages; use `context-degradation`, `context-compression`, `context-optimization`, `filesystem-context`, `runtime-continuity` as needed) |
| Consequential experiments, material implementation, new/edited tests, math derivations, correctness failures, review/acceptance, infra changes, behavioral drift | `deepseek-research-reliability` (risk-tier gates, requirements matrices, discriminating tests, adversarial review, evidence records; load `references/checklists.md` when needed) |
| Continuation/idle diagnosis, native goal/automation, supervisor, quota waiting, restart/compaction recovery, duplicate protection | `persistent-research-execution` (state machine, event-driven continuation, bounded recovery; `docs/research/persistence/`) |
| Adopt accepted protocol at boundary | this skill + `docs/research/RESEARCH_STATE.md` |

Third-party skills are advisory; their interactive, human-approval, worktree,
commit-all, or destructive-reset instructions are overridden by `AGENTS.md`.

## Context, allowance, and reliability discipline

Treat context and included subscription allowance as persistent operational
constraints. Keep prompt structure cache-friendly, externalize durable research
memory to files, keep raw logs on disk and read targeted summaries, and use
`docs/research/context_dashboard.py` for deterministic local monitoring. Load
`continuous-context-management` at new phases, thresholds (~50/65/75/85/90%),
suspected degradation, before/after compaction, provider failure/model change,
abnormal allowance use, checkpoints, and periodic operations reviews. Never reset
sessions on a fixed schedule or for cache-hit rate alone; never enable paid
fallback or exchange research quality for token savings.

For consequential experiments/implementation/review, load
`deepseek-research-reliability` and apply risk-tiered requirements matrices,
test discrimination/mutation probes, post-edit verification, evidence-backed
claims, fresh-context/adversarial review, and bounded repair. Use deterministic
checks in `docs/research/reliability/`; do not add large permanent reliability
prompts or install executable plugins/dependencies without authorization.

For continuation and recovery, load `persistent-research-execution`: prefer
native same-session `/goal`; at idle/restart/quota/provider faults use the durable
state machine, checkpoint, and `docs/research/persistence/supervisor.py`
(dry-run default). Do not duplicate active jobs or install plugins/OS tasks
without explicit authorization.

## Resource and context discipline

Preserve the main agent's prompt-cache efficiency and free-model allowance:
keep system instructions/tool definitions stable; load specialized skills only
when relevant; do not repeatedly inject full skill documents; keep raw logs on
disk and read targeted summaries; prefer deterministic local computation over
LLM calculation; use subagents/parallelism only when expected research value
justifies extra consumption; avoid narrative status spam. Never activate paid
fallback, API keys, credit purchases, or paid services. If quota is exhausted,
use only authorized free-model behavior or wait for reset.

## Resumption checklist

1. Read `TASK.md`, `AGENT_CURRENT.md`, `CONSTRAINTS.md`, `docs/research/RESEARCH_STATE.md`.
2. Check `git status`, current seeds, and any in-flight experiments/artifacts.
3. Read only the named checkpoint/evidence and relevant hypothesis entries.
4. Load the minimum skills for the next stage per the activation matrix.
5. Complete or safely checkpoint in-flight work before changing protocols.
