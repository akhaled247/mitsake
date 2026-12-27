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

## Stage-aware methodology (authoritative contract)

Read `docs/research/METHODOLOGY.md` at every stage boundary. There are four
prospectively labeled stages: **exploration**, **mechanism development**,
**confirmation**, and **promotion**. *Be permissive about discovery, demanding
about evidence, and strict about promotion.*

- **Exploration** permits adaptive hypotheses, informal diagnostics, unusual
  observations, previously failed directions, combined mechanisms, alternative
  architectures, expensive feasibility/recoverable-value probes, and explicitly
  isolated privileged-information diagnostics. It needs only lightweight
  provenance (what was investigated, observations, uncertainty, artifacts,
  revision/environment); formal preregistration, statistical significance,
  minimum n/power, production clock compliance, and immediate champion
  superiority are **not** prerequisites. Do not claim strength, reserve official
  seed blocks, or promote defaults from exploration.
- **Mechanism development** supports iterative probes, ablations, interactions,
  alternative representations, and progressive feasibility/cost evaluation with
  lightweight `mechanism_development` records. A costly mechanism may continue
  when recoverable value and an optimization/conditional path are documented;
  development data never counts as independent confirmation.
- **Confirmation** retains all rigorous requirements: prospective design/
  preregistration, frozen candidate/config, controls/opponent/lexicon/clock
  matching, fresh independent seed block, audits, prespecified analysis/stopping,
  uncertainty, raw artifacts, and independent verification.
- **Promotion** retains existing `champion-promotion` correctness/regression/
  native/timing/integration/adoption requirements. Exploration freedom never
  relaxes production gates.

Historical verdicts remain valid for the tested configuration/cohort; they are
not automatic proof that an underlying mechanism is exhausted. Reconsideration
requires a recorded material difference (representation, objective, evaluator,
activation, foundation fix, complementary mechanism, distribution/compute
change) and fresh independent evidence for any later confirmation. Never use a
stage label to bypass confirmation/promotion safeguards. Use
`reliability_gate.py check-record` (stage-aware) and
`discovery_tools.py validate-proposal --stage ...`; templates are in
`docs/research/reliability/`.

## Research objective

Maximize **statistically validated playing strength** against strong fixed
reference engines under clearly defined, fair computational budgets. Treat
throughput, memory, search depth, and evaluation accuracy as secondary unless
they demonstrably transfer to playing strength. Official/confirmatory seed
blocks and `docs/plan/benchmark-seeds.md` are required for confirmation and
promotion; exploratory/development local diagnostics may use explicitly labeled
local fixtures/local seeds but never official-block claims, never reuse
`CONSUMED` / `INVOKED_RETIRED` / `RETIRED` / forbidden blocks, and never count
as strength evidence.

## Research loop (bounded cycle, stage-proportional)

1. **Inspect state.** Read `TASK.md`, `AGENT_CURRENT.md`, `CONSTRAINTS.md`,
   `docs/research/METHODOLOGY.md`, `git status`, current `RESEARCH_LOG.md`/vault
   entries, and the named checkpoint. Check `docs/research/RESEARCH_STATE.md`
   and `docs/research/EXPERIMENTS.jsonl` selectively.
2. **Identify the most important unresolved limitation or opportunity.** Use
   observed weaknesses, anomalies, recoverable-value questions, and conditional
   historical evidence — not procedural convenience.
3. **Generate competing hypotheses independently first** (before loading detailed
   historical conclusions), then retrieve selective historical/contradictory
   evidence with `research_evidence.py`/`scientific_support.py`. State
   mechanism, prediction, and falsification/observable implications. Keep
   independent alternatives and consider mechanism combinations.
4. **Label stage and prioritize.** Choose exploration, mechanism development,
   confirmation, or promotion prospectively. Estimate expected information gain,
   potentially recoverable strength, unresolved uncertainty, feasibility/cost,
   and implementation effort. Record ranking/portfolio rationale in the existing
   hypothesis backlog/roadmap; do not repeat an unchanged failed configuration
   on the same cohort.
5. **Select the smallest informative probe appropriate to the stage** (or a
   justified coupled package). Exploration/development may investigate
   unconventional or expensive mechanisms, complementary combinations, and
   isolated privileged diagnostics; confirmation requires a sufficiently
   specified candidate and new prospective design.
6. **Use stage-proportional design/records.** Exploration/development: lightweight
   provenance and adaptive probes; no formal preregistration/power/production
   timing prerequisite. Confirmation: prospective preregistration, fixed
   candidate/config, fresh independent seeds, controls, analysis/stopping plan,
   and reliability verification. Promotion: existing adoption/correctness gates.
7. **Implement minimally and reversibly.** Isolate scope; preserve unrelated
   work; work in the existing checkout; do not create another worktree/session
   unless an active route explicitly permits isolation. No engine source edits
   from side sessions. Prototypes may be exploratory/opt-in, but public-
   information, restricted-asset, and state-integrity boundaries always apply.
8. **Run correctness checks** appropriate to the changed surface (focused checks
   for prototypes; route-required full gate before retain/commit/promote).
   Treat correctness as a hard constraint, separate from optimization targets.
9. **Execute controlled probes/measurements.** Keep raw outputs on disk; read
   targeted summaries. Preserve provenance, versions, environment, and timing
   logs. Use local fixtures/local seeds for exploration/development and fresh
   official blocks only for confirmation/promotion.
10. **Analyze at the appropriate level.** Exploration: patterns, anomalies,
    bounds, feasibility, competing explanations. Development: mechanism,
    activation, interactions, ablations, cost/optimization path. Confirmation:
    prespecified statistical analysis with paired/cluster uncertainty and
    multiplicity/stopping discipline. Never convert development data into
    independent confirmation.
11. **Decide stage-appropriately.** Exploration produces questions/opportunities,
    not strength claims. Development decides whether a credible realizable
    mechanism exists and what still needs confirmation. Confirmation applies its
    prospectively specified gates; inconclusive/failed candidates are
    cohort/configuration-scoped, not automatic mechanism exhaustion.
12. **Record findings in the existing structure.** Confirmations append
    `docs/research/EXPERIMENTS.jsonl` and vault artifacts; exploration/development
    use lightweight stage records in `docs/research/reliability/records/` and
    vault artifacts, with `reliability_gate.py check-record` when claimed.
    Preserve unexpected observations and negative/inconclusive results.
13. **Update hypothesis backlog/state and checkpoint pointers** at safe
    boundaries; do not stop for approval unless genuinely blocked or an
    owner-only decision is required.

## Statistical acceptance standards

Detailed checklist: `references/statistical-acceptance.md`.

These standards govern **confirmation/promotion strength claims**, not
exploration/mechanism-development probes. Require, before any strength claim:
fixed reference-engine versions/configs; identical dictionary, rules, and
evaluation conditions; comparable per-move computational budgets; recorded
seeds; paired simulations or common random numbers where appropriate; balanced
start positions and player assignments; independent validation seeds;
confidence intervals and effect sizes; explicit sample-size rationale;
multiplicity safeguards; sequential-testing control when stopping adaptively;
separation of exploratory vs confirmatory evidence; benchmark-overfitting
protection; and multiple opponents where practical.

Never declare a candidate stronger from a few wins or from a proxy metric alone.
Treat exploration/development warnings as conditional evidence about the tested
configuration/cohort; investigate proxy-transfer discrepancies rather than
treating a failed proxy as universal mechanism disproof. Track win rate, score
differential/spread, Elo where appropriate, computational cost, and uncertainty.
Keep heuristic score-rate screens separate from external playing-strength claims.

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
| Authoritative stage-aware methodology | `docs/research/METHODOLOGY.md` |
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

Confirmed experiment records must carry at least: experiment id, date, hypothesis,
mechanism/change, code revision, config, seeds (including fresh-seed block),
benchmark command, computational budget, primary/secondary metrics, uncertainty,
outcome, artifact path, and next action. Append; never overwrite old records.
Exploration/mechanism-development records use the lightweight stage templates
(`exploration_record_template.json`, `mechanism_development_record_template.json`)
and carry what was investigated/observed/uncertain plus revision/environment/
artifacts; they do not claim confirmation. Another agent must be able to resume
from these artifacts without the chat log.

## Strategic research loop

Periodically (e.g., after every few closed experiments, or when the next move is
unclear) run a synthesis/critical-review pass using `statistical-analysis`,
`scientific-critical-thinking`, and `peer-review` (for protocols/results as
appropriate). Investigate:

- Why promising approaches succeeded or failed.
- Which failures are candidate/cohort/implementation/proxy-specific versus unresolved mechanism questions; what material difference could justify reconsideration or recombination?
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

| Stage / purpose | Load / use |
| --- | --- |
| Methodology / stage selection | `docs/research/METHODOLOGY.md` (read first; not a full skill body) |
| Cycle routing, bounded loop, state preflight | repo skill `scrabble-autoresearch` (+ this protocol) |
| Exploration hypotheses, unusual observations, architecture generation | `scientific-brainstorming`, `hypothesis-generation`, `interdisciplinary-algorithm-discovery` (selectively) |
| Research direction / portfolio / strategic synthesis | `scientific-brainstorming`, `scientific-critical-thinking`, `peer-review` |
| Confirmation/promotion experiment design, sample size, sequential stopping | `experimental-design`, `statistical-power` (after stage is confirmation) |
| Search / opponent-model / domain mechanism | `scrabble-search-and-opponent-modeling` |
| Prototype/development implementation and code changes | `research-to-implementation`; `deepseek-research-reliability` for changed-surface checks/review |
| Correctness failure / bug | `systematic-debugging` |
| Profiling / performance bottleneck | `rust-performance`, `performance-optimization`, `search-diagnostics` |
| Experimental evaluation / effect sizes / uncertainty | `statistical-analysis`, `exploratory-data-analysis` |
| External evidence / literature | `literature-review`, `paper-lookup` |
| Self-review / fresh-context review | `deepseek-research-reliability` + `systematic-debugging`; follow root `AGENTS.md` (no spawned sessions) |
| Confirm / close / claim / promote | `deepseek-research-reliability` + `champion-promotion`, `engine-strength`, `match-experiment` |
| Context thresholds, degradation, compaction, recovery, model change, allowance review | `continuous-context-management` (load only at those stages; use `context-degradation`, `context-compression`, `context-optimization`, `filesystem-context`, `runtime-continuity` as needed) |
| Confirmation/implementation correctness, tests, math derivations, review/acceptance, behavioral drift | `deepseek-research-reliability` (stage-proportional risk steps; strict matrices/tests/review for confirmation/promotion) |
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
