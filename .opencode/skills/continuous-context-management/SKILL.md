---
name: continuous-context-management
description: >-
  Persistent context-management and inference-efficiency policy for long-running
  autonomous Scrabble research. Use at new research phases, context thresholds,
  signs of context degradation, before/after compaction, after provider failure
  or model change, for abnormal allowance use, checkpoints, and periodic
  operational reviews. Supplements AGENTS.md/CONSTRAINTS.md and the unified
  research protocol; never overrides formal gates or restarts the main session.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-25"
---

# Continuous context management (Mitsake)

Treat context management as a persistent operational responsibility and optimize
for **validated playing-strength progress per unit of included subscription
allowance and elapsed research time**. Never optimize cache-hit percentage,
context length, token throughput, turns, experiment count, or continuous model
activity in isolation. A smaller/cleaner context with slightly lower cache hit
rate may be better if it improves reasoning or reduces allowance use.

## Authority and scope

`AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`, `AGENT_CURRENT.md`, the unified
`scrabble-autonomous-research` skill, and formal adoption/seed/integrity gates
win over this skill. Do not edit active engine source from a side session; do not
weaken tests, change seeds/criteria after results, or enable paid fallback. If a
third-party skill requests human approval, a visual server, or destructive git
operations, use only its domain guidance. Cooperate with OpenCode's built-in
compaction; do not build a competing summarizer unless the existing mechanism
fails and the change is explicitly sponsored.

Verified installed environment and API facts:
`docs/research/OPENCODE_CONTEXT_MECHANISMS.md`. Live dashboard artifacts:
`docs/research/CONTEXT_STATE.md`, `CONTEXT_METRICS.jsonl`, `SESSION_CHECKPOINT.md`.
Run the local monitor (no LLM):
`mitsake/.venv/Scripts/python.exe docs/research/context_dashboard.py --record`
(add `--session <id>` for a non-current session).

## 1. Preserve cache-friendly prompt structure

Where supported by the installed harness (OpenCode 2.6.7):

- Keep stable system instructions and tool definitions/order at the front. Do not
  reorder tools, rename stable instructions, or churn `AGENTS.md` unnecessarily.
- Append new information and tool results; avoid rewriting earlier conversation
  or reconstructing full history.
- Never insert changing timestamps, turn counters, status banners, or experiment
  summaries into stable prompt prefixes. The built-in date/system block is
  harness-managed; don't add more volatile text.
- Avoid unnecessary model/provider/reasoning-effort/session switches and avoid
  pointless BTW/synthetic injections. Each injection is extra context and shifts
  the request; only inject decisions the main agent actually needs.
- Load each relevant skill once per task phase; do not repeatedly load the same
  skill body or unrelated skills. Skill bodies are appended to the conversation
  by the `skill` tool; supporting files are read only when needed.
- Prefer concise references to files/IDs over pasting large blocks.
- Filesystem edits alone do not necessarily change the prompt prefix; they matter
  only if a later read/tool result or instruction source (e.g. `AGENTS.md`,
  loaded skill) is rendered into the request. Verify with `context/raw` before
  blaming file edits for cache misses.
- Preserve stable prefixes while they remain correct, but never retain stale or
  wrong instructions just to protect cache. Correctness outranks cache. After an
  intentional change (e.g. instruction/skill update), keep the new structure
  stable and accept the one-time cache rebuild.

## 2. Adaptive context-utilization thresholds

Use `window.measured` and the conservative `estimatedTotal` from
`/api/experimental/session/<id>/context/usage`; current model window is 1,000,000
tokens, auto-compaction trigger 850,000 (15% buffer/reserve 150,000). These are
initial heuristics, not immutable rules — adjust to observed model behavior,
output reservation, tool-result sizes, and OpenCode compaction behavior.

| Utilization | Default policy |
| --- | --- |
| 0–50% | Normal operation; preserve cache stability. |
| 50–65% | Attention to growth/redundancy; trim tool-output habits; avoid unneeded skill/reload churn. |
| 65–75% | Prepare a durable research checkpoint and identify removable context/reference-only material. |
| 75–85% | Evaluate selective pruning or controlled compaction at a safe experiment boundary; refresh checkpoint and confirm what is safe to drop; do not auto-compact solely for crossing a number. |
| 85–90% | Prioritize checkpointing and context-recovery preparation; coordinate with auto-compaction (trigger 850k) and avoid starting large new work. |
| Above 90% | Avoid starting large new tasks until headroom is restored; recover via checkpoint + controlled compaction/transition at safe boundary. |

Reserve capacity for reasoning output, large tool results, unexpected debugging,
analysis, checkpoint creation, and failure recovery. Do not wait for exhaustion;
do not automatically compact merely because a threshold crossed. OpenCode auto
compaction is on by default (`buffer` 15%, `keep.tokens` 15,000, background
summary on); cooperate with it rather than competing. See
`docs/research/OPENCODE_CONTEXT_MECHANISMS.md` for exact verified behavior.

## 3. Detect degradation independently of utilization

Monitor for: re-investigating resolved questions; forgotten experiment
conclusions; contradictions with established state; reimplementing rejected
approaches; repeated reading of same files without purpose; stale codebase
assumptions; loss of primary objective; confusing exploratory vs confirmed
results; repetitive tool calls; reasoning without progress; increasing
implementation errors; ignoring acceptance criteria; inability to name the next
meaningful experiment; rising latency/allowance with flat research productivity.

When symptoms appear, distinguish context degradation from insufficient reasoning
capability, poor methodology, stale information, or an actual software defect
(use `context-degradation` for diagnosis). Do not automatically blame context
length. If degradation is likely, prefer targeted recovery (reload the concise
checkpoint, verify state, remove stale/irrelevant references, then bounded
compaction/transition only if needed) before full session replacement.

## 4. Externalize research memory; tiered memory

The conversation is temporary working memory; durable files are the source of
truth. Reuse existing documentation established by the research protocol; do not
duplicate it.

- **Level 1 — immediate working context:** active hypothesis, relevant source
  files/diffs, current implementation, focused tests, current measurements,
  immediate next action. Keep only what the current decision needs.
- **Level 2 — persistent operational memory:** `docs/research/SESSION_CHECKPOINT.md`,
  `RESEARCH_STATE.md`, `TASK.md`, `AGENT_CURRENT.md`, baseline/registry, active
  experiments, roadmap, constraints, decisions.
- **Level 3 — structured research archive:** `EXPERIMENTS.jsonl`,
  `HYPOTHESES.md`, `RESULTS.md`, `NEGATIVE_RESULTS.md`, `RESEARCH_ROADMAP.md`,
  `LITERATURE.md`, `SKILLS_MANIFEST.md`, vault `RESEARCH_LOG.md`,
  `EXPERIMENT_REGISTRY.md`, closed experiment artifacts, paper/reference indexes.
- **Level 4 — raw evidence:** simulations/game records, profiling traces,
  datasets, benchmark stdout/stderr, debug logs, large sources/papers on disk.
  Preserve raw evidence for reproducibility; retrieve only relevant slices via
  identifiers, searches, bounded reads. Never repeatedly load entire archives.

Refresh `SESSION_CHECKPOINT.md` at phase boundaries, before compaction/transition,
after recovery, and after material findings. Keep it concise enough to fit a
fresh context without reconstructing history. Include: objective; baseline/best
validated engine; relevant git revisions and uncommitted changes; active
hypotheses/experiments/configs/seeds; running processes/jobs and exact resume or
inspect commands; recent validated findings; important negative results; open
technical issues; statistical acceptance criteria; immediate next actions;
relevant skill names; supporting file references. Do not copy raw logs/results
into the checkpoint; keep IDs and paths. Use `context-compression` for
checkpoint quality and `runtime-continuity` for crash/handover safety.

## 5. Cache-aware tool-output management

- Redirect extensive simulation/benchmark output to files; return concise
  summaries and machine-readable JSON/CSV/experiment artifacts.
- Read bounded slices of large logs (line ranges, grep/JSON queries); aggregate
  repeated errors by category/frequency and extract only relevant stack frames.
- Search before reading whole files; read full files only when correctness needs
  it; never repeatedly read unchanged files; use diffs for incremental changes.
- Do not dump complete datasets into the conversation; compute statistics,
  confidence intervals, Elo estimates, tables, and summaries with local scripts.
- Preserve complete raw outputs on disk for later inspection and reproducibility.
  Reduce model-facing context, not scientific transparency.
- Use blocking waits/completion notifications or bounded polling for long jobs;
  avoid rapid status polling and avoid asking the model to inspect intermediate
  progress when no decision is needed.

## 6. Checkpoint before compaction/reset/transition

Before deliberate compaction, reset, or session transition:

1. Identify active experiments/background processes and whether they will survive.
2. Persist the updated `SESSION_CHECKPOINT.md` and relevant research-state files.
3. Record active code revision (`git rev-parse HEAD`) and exact uncommitted
   diffs/untracked files; do not reset/discard unrelated work.
4. Record exact experiment configs, commands, and random seeds/reserved blocks.
5. Record pending decisions and supporting evidence/artifacts.
6. Preserve unresolved hypotheses and known failure modes.
7. Record raw result locations.
8. Record the next executable action (exact command or edit/test step).
9. Verify the checkpoint is independently readable (fresh reader can act).
10. Ensure ongoing local computations will not be unintentionally terminated.

After compaction/recovery:

- Reload only the concise checkpoint and verify actual repo + process state
  (`git status`, actual job/process checks); reconcile checkpoint against files.
- Resume the existing experiment or select the next appropriate experiment.
- Reload specialized skills only when needed; do not reconstruct the full history
  or restart completed experiments.

OpenCode supports manual compaction via the local session API
(`opencode api post /api/session/<id>/compact --data '{}'`), which runs at the
next safe point before waiting prompts; automatic compaction is on by default.
If tools cannot safely control compaction, prepare the checkpoint and let
OpenCode handle it. Never kill simulations to compact unless explicitly required.

## 7. Reset policy

Do not reset sessions on a fixed time schedule, solely because context is large,
or preserve a dysfunctional session solely for high cache hit rate. Reset/compact
only when justified by: imminent exhaustion; demonstrated degradation; excessive
irrelevant history; measured allowance efficiency improvement; natural major
phase transition; or unrecoverable session/provider failure. Prefer the least
disruptive intervention that restores productive research. Schedule maintenance
at natural experiment boundaries or while local simulations continue
independently.

## 8. Monitor allowance and inference-efficiency budget

Use actual local telemetry: `/api/experimental/usage/limits` gives OpenCode Go
meter percentages (`rolling` 5-hour window = 20% of monthly allowance, `weekly`
50% resets Monday 00:00 UTC, `monthly` billing-cycle reset), `limited` flags, and
`resetsAt`; `/api/experimental/session/<id>/context/usage` and SQLite assistant
messages give token/cache/context data; `opencode stats --json` gives local
token/tool aggregates. Docs state Go responses also report per-request
`opencode.allowance`, but that per-request value was not exposed in inspected
local DB/API/logs — do not invent it; track aggregate meters and snapshot deltas.

Track: cached input, uncached input, total input, output, reasoning, context
utilization, weighted cache-hit rate, included allowance consumed, rolling/
weekly/monthly meters and reset times, model/effort, turns, completed
experiments, validated improvements. Do not confuse provider list prices with
included allowance accounting. Compute aggregate cache efficiency as
`cacheRead / (input + cacheRead + cacheWrite)` over the period (weight by token
volume; never average per-request percentages). Track rolling ~1h, 5h, 24h, 7d
and billing period via `context_dashboard.py`; snapshot `CONTEXT_METRICS.jsonl`
to estimate rates and project exhaustion honestly; distinguish noise from trend.

**Inference-efficiency budget:** sustain workload while retaining roughly 15–25%
subscription headroom where practical (initial target, not provider requirement;
adjust to actual allowance/productivity). If projected consumption is excessive,
investigate in this order: (1) redundant tool calls, (2) excessive tool-output
ingestion, (3) repeated file reads, (4) repetitive reasoning, (5) unnecessary
context reconstruction, (6) cache invalidation, (7) excessive context growth,
(8) unnecessary parallel agents, (9) excessive reasoning effort for routine tasks,
(10) model selection. Eliminate waste before reducing research quality. Never
automatically downgrade DeepSeek High to Low; use lower effort only if supported
and measured beneficial, avoiding frequent changes that disrupt cache/stability.
Reserve stronger reasoning for direction-setting decisions. Never buy credits or
enable paid inference.

## 9. Local computation, model switching, fallback

Direct computation with local deterministic scripts for simulations,
aggregation, confidence intervals, Elo, statistical tests, sweeps, regression
tests, profiling, benchmarks, data transforms, scheduling, process checks, and
compact summaries. Avoid model involvement when no reasoning decision is needed.

DeepSeek V4.1 Flash High remains primary unless the user changes it. On a
required model transition: update checkpoint; preserve original session where
supported; transfer concise state (not full transcript); verify new model knows
objective/constraints; keep identical correctness/statistical standards; track
cache and allowance effects; avoid repeated switches without demonstrated gain.
If included Go allowance is exhausted: use only authorized free models if
available/configured, otherwise wait for reset and preserve state; allow local
computations to finish; never enable paid fallback or circumvent limits. When
preferred model returns, resume from durable checkpoint + existing session state
where possible.

## 10. Measure context-management interventions

Reliability integration: do not add a large permanent reliability prompt; use
on-demand `deepseek-research-reliability`, compact review packets, structured
verification records, and event-triggered reminders. Track additional allowance
consumed by review/verification and whether it reduces rework/invalid experiments.
Completion gates and verification evidence are required at experiment/acceptance
boundaries (see `docs/research/reliability/reliability_gate.py`), not only when a
session ends. If no alternative model is authorized, use deterministic checks +
fresh-context same-model review; never enable paid cross-model review.

Persistence integration: context management cooperates with
`persistent-research-execution`. Refresh `SESSION_CHECKPOINT.md` before restart or
compaction; preserve raw jobs/logs while the model session is idle or restarted;
do not reset sessions merely because they are idle; quota/provider waiting uses
the state machine. Native `/goal` pauses on server restart; checkpoint + supervisor
resume preserve cache/session/model rather than rebuilding fresh context.

When changing a significant practice (thresholds, compaction timing, tool-output
capture, skill activation, session transition, model/effort), record before/after:
configuration; context utilization; weighted cache-hit rate; uncached input;
output/reasoning consumption; allowance/hour; allowance/completed experiment;
experiment completion rate; correctness; repeated-work frequency; human
interventions; recovery reliability. Compare equivalent workloads where
practical; change one major parameter at a time unless recovering. A change is
successful only if research quality is preserved/improved and cost/reliability/
useful throughput improves — reducing tokens alone is not success.

## 11. Dashboard and operational review

Lightweight deterministic artifacts (no always-running LLM):
`docs/research/CONTEXT_STATE.md` (current utilization, recent weighted cache hit,
recent token/allowance use, projections, last checkpoint/compaction, active
experiment/objective pointer, recommended action), `CONTEXT_METRICS.jsonl`
(append-only snapshots), `SESSION_CHECKPOINT.md`, and
`docs/research/context_dashboard.py`. Document unavailable metrics explicitly
(per-request allowance, exact provider cache TTL, hidden provider internals).

Activate this skill only at: new research phase; approaching thresholds; detected
degradation; before/after compaction; recovery from provider failure; model
change; abnormal allowance consumption; long-running checkpoint preparation; or
periodic operational reviews. Do not load its full body every turn. Referenced
skills: `context-fundamentals`, `context-degradation`, `context-compression`,
`context-optimization`, `filesystem-context`, `memory-systems`,
`runtime-continuity`, `long-horizon-prompting`.
