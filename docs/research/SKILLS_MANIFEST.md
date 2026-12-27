# Skills manifest and provenance

**2026-12-27 autonomy-first consolidation:** `scrabble-autonomous-research` is
the single research loop; `scrabble-autoresearch` is a short route alias rather
than a competing protocol. `deepseek-research-reliability` and
`interdisciplinary-algorithm-discovery` were condensed to on-demand
domain/verification guidance. The bootstrap is `AGENTS.md` + `TASK.md` +
`CONSTRAINTS.md` + `SUPPORT_MANIFEST.md`; skill bodies are not preloaded.
Support commands and artifact-capture/seed automation live in
`docs/research/SUPPORT_MANIFEST.md` / `harness_support.py`. No skills were
deleted and no third-party provenance was altered.

Installed/verified: 2026-12-25 by side session `ses_d4f64a12effeZo9Hd3fPmpVCQD`.
Discovery verified through OpenCode 2.6.7 (`skill` tool advertised new skills
immediately after creation). No paid services, API keys, or executable plugins
were added. No engine source/default/seed files were changed.

## Primary autonomous experiment-loop implementation (selected)

**`.agents/skills/scrabble-autoresearch/SKILL.md`** (repo-local, pre-existing).
Selected as the one primary bounded experiment-loop implementation because it is
already route-integrated, respects `CONSTRAINTS.md`/seed/adoption gates, and
avoids competing frameworks. The new unified protocol
(`.opencode/skills/scrabble-autonomous-research/SKILL.md`) wraps it with
scientific methodology, statistical acceptance, persistent memory, and strategic
synthesis. No external experiment-loop framework was activated.

## New project-local skills (created here)

| Skill id / path | Intended use | Source/provenance |
| --- | --- | --- |
| `scrabble-autonomous-research` — `.opencode/skills/scrabble-autonomous-research/SKILL.md` + `references/statistical-acceptance.md` | Unified research loop, statistical acceptance, correctness/integrity, persistent memory, strategic synthesis, selective skill activation | Project-local original, integrates existing/installed skills; repo HEAD at install `80530a55` |
| `scrabble-search-and-opponent-modeling` — `.opencode/skills/scrabble-search-and-opponent-modeling/SKILL.md` | Domain reference for IS-MCTS/determinized search, expectimax/alpha-beta, proof-number/endgame solving, transposition/move ordering, opponent rack/choice inference, variance reduction, risk-sensitive and learned evaluation | Project-local original based on cited literature in the repo handoff; route gates defer to existing skills |
| `continuous-context-management` — `.opencode/skills/continuous-context-management/SKILL.md` | Persistent context-utilization thresholds, cache-friendly prompt discipline, degradation detection, externalized/tiered memory, cache-aware tool-output management, pre-compaction checkpointing, reset policy, allowance monitoring/headroom budget, local-compute preference, model-switch/fallback safety, intervention measurement, dashboard policy | Project-local original adapted to verified OpenCode v2.6.7 mechanisms; integrates the context-engineering skills below |
| `deepseek-research-reliability` — `.opencode/skills/deepseek-research-reliability/SKILL.md` + `references/checklists.md` | Risk-tiered DeepSeek reliability compensation: requirements-to-test traceability, test discrimination/mutation probes, independent oracles, property/metamorphic checks, regression retention, post-edit verification, evidence-backed claims, scientific/math and imperfect-information checks, fresh-context/adversarial review, bounded repair, local benchmark, completion gates | Project-local original integrating official/independent evidence and Modulator methodology audit; deterministic scripts under `docs/research/reliability/` |
| `persistent-research-execution` — `.opencode/skills/persistent-research-execution/SKILL.md` | Persistence/fault recovery: completion distinctions, native `/goal`/automation behavior, durable state machine, event-driven continuation, stall/quota/provider recovery, duplicate protection, bounded circuit breakers, OS persistence plan, monitoring | Project-local original; verified native OpenCode v2.6.7 state + deterministic `docs/research/persistence/supervisor.py` and mock tests |

## Persistence / termination investigation (2026-12-26)

- Diagnosis: `docs/research/persistence/TERMINATION_DIAGNOSIS.md`. Main session
  native goal was `paused` with reason `The server restarted while the goal was
  active` (rounds 0/50); another session paused on free usage limit. With goal
  paused, normal assistant `finish=stop` -> idle stops research. Running local
  job record exists and must not be duplicated/killed. Compaction succeeded
  (`compactionCount` observed 1 then 2); no evidence of maxRounds/stalls/output
  limit/permission/OS sleep causing the main stop.
- Native OpenCode v2.6.7 `opencode.goal` verified: `/goal` command, same-session
  reviewer verdicts, 50 rounds/3 stalls/30min wait cap, state in KV, pauses on
  restart, `/goal resume` via `POST /api/session/<id>/command
  {"name":"goal","text":"resume"}`; native Automations exist (SQLite) but none
  configured; GPT "Persistent" variant not applicable to DeepSeek.
- Plugin audit: `docs/research/persistence/PERSISTENCE_PLUGIN_AUDIT.md`. Rejected
  duplicate/heavy controllers (`opencode-loop`, legacy goal plugin, openloop,
  opencode-autoresearch); `opencode-auto-resume` (GPL, complex) and
  `opencode-watchdog` (report-only) audited, not installed. No executable plugin
  installed/activated; no OS task/service created.
- Deterministic supervisor: `docs/research/persistence/supervisor.py` (stdlib,
  local API + read-only SQLite, dry-run unless `--act`, lock/idempotency/backoff/
  circuit breaker/user control, quota/job/goal checks); mock tests in
  `test_supervisor.py` pass; live read-only status verified main paused-goal
  diagnosis. OS persistence instructions prepared only in `OS_PERSISTENCE.md`
  (Windows Task Scheduler/service; requires explicit approval).

## DeepSeek reliability + Modulator investigation (2026-12-26)

- Evidence register: `docs/research/reliability/DEEPSEEK_EVIDENCE_REGISTER.md`
  (DeepSeek HF model card/API release docs, Bito independent eval, PathGuided
  Workhorses preprint not peer reviewed; Reddit community links returned 403 and
  remain low-confidence anecdotes). Key observed pattern: DeepSeek competitive at
  tracing/tool use, weaker at implementation, self-audit, scientific math;
  runtime guidance + fresh-context review improved coding/review pass rates in
  Workhorses but does not establish frontier equivalence and used non-OpenCode
  provider routes.
- Modulator (`PathGuided/modulator` @ `34d29093a195fa739ad651286458b65980e91d4c`,
  Apache-2.0): audited, **not installed/activated**. OpenCode 2.6.7 is explicitly
  verified by its `opencode2` adapter; offline adapter tests passed 16/16 non-live
  (live skipped); Node installed v22.17.0 is below required >=22.19.0. OpenCode 2.x
  supports `tell`, `refuse_call`, `change_output`, `refuse_finish` (2.6.7+), but
  **not** `isolated_review` (`fresh-self-review` off); witness/review needs extra
  billing/credentials. Profiles target official DeepSeek/Isoquant routes, not
  OpenCode Go. Full report: `docs/research/reliability/MODULATOR_COMPATIBILITY.md`.
  Activation requires explicit user authorization + Node/dependency/config decision.
- Testing tooling assessment: `docs/research/reliability/TESTING_TOOLING.md`.
  Project has ~349 Python test files (pytest 9.1.1, sympy/numpy installed;
  hypothesis/z3/scipy/etc absent) and ~250 Rust test markers (cargo/rustc
  installed; cargo-mutants absent); Go installed but `engine/` has no Go code.
  No new executable/dependency or external testing skill installed; Hypothesis,
  Z3, rapid, cargo-mutants are recommendations requiring approval.
- Deterministic local tools added: `reliability_gate.py` (matrix/record/diff
  audit), `mutation_probe.py` (isolated temp git worktree), 
  `score_reliability_benchmark.py` + `benchmark_cases.json`, templates, and
  self-test evidence `docs/research/reliability/SELF_TEST_EVIDENCE.md`.

## Context-engineering skills installed under `.opencode/skills/` (2026-12-25)

Source repo: `muratcankoylan/Agent-Skills-for-Context-Engineering` @
`0129d834c3f03effb7567ab54560ab67c5aa4048` (18.6k stars, pushed 2026-12-24;
verified actual nested skill names with `--full-depth`; install staged/audited
then copied to `.opencode/skills`). All files scanned: no network/credential,
destructive, or paid-dependency instructions; bundled Python scripts are
deterministic stdlib offline teaching aids. Registry scanner: all Gen Safe /
Socket 0; Snyk Low–Med only.

| Skill id / path | Hash (`skills-lock`) | Intended use |
| --- | --- | --- |
| `context-fundamentals` — `.opencode/skills/context-fundamentals/` (3 files) | `133ab62dae45502b35242619cb4083b9023cd154d5ab3a8d8104ad57a7ae06b1` | Reconstruct visible evidence/capacity; distinguish retrieval vs attention/position effects; source inventory |
| `context-degradation` — `.opencode/skills/context-degradation/` (3 files) | `50577f9f717fc88eef927855dde6451330f526b2e9c4af22a62c017050bf8fd7` | Diagnose recall failures, test instruction placement/stale/conflicting evidence, choose reversible repair |
| `context-compression` — `.opencode/skills/context-compression/` (4 files) | `d1ca3aa47f08babf59afd1d9d59db9da6c729fdac5b206f5c5ef70dc0ba115b3` | Write/verify resumable checkpoint preserving decisions, corrections, open checks |
| `context-optimization` — `.opencode/skills/context-optimization/` (3 files) | `278bbdad89e6f03a6fa73da6438065c27ebcf0d05f378b4a5d8dff9d79cbcf76` | Budget fit/payload room; compare masking/narrowing/cached-prefix changes with matched evidence |
| `filesystem-context` — `.opencode/skills/filesystem-context/` (3 files) | `a569f253dacc1ec9347b1f840c5d39c020b1d5bd41066907fb65bb3604a60687` | Move bulky results/logs to files, bounded reads/continuations, scratchpad/handoff discipline |
| `memory-systems` — `.opencode/skills/memory-systems/` (3 files) | `ff23d26cbaa9d6d5872ffc1c6975a09889c9da43a7bbab10f2e8e9423db4d3d4` | Durable cross-session memory: source IDs, labels, corrections/history, retrieval choice from observed misses (file-backed baseline preferred) |
| `runtime-continuity` — `.opencode/skills/runtime-continuity/` (2 files) | `2c1fb6c1752006ebd7f2431863d00fb5013a1558e367e361f9277047413c4e6e` | Crash/timeout/handover: verify repo revision, ownership/pending effects, safe resume |
| `long-horizon-prompting` — `.opencode/skills/long-horizon-prompting/` (6 files) | `d0bf96f216977e2c201a39d7541cd1bc5a3f56665ee87f09a43393d4168e3de6` | Briefs/launch prompts for long-running autonomous workers; acceptance/falsification clauses and interruption survival |

## Context-engineering candidates not installed

| Candidate | Reason |
| --- | --- |
| `self-managed-context` | Requires harness support for live transcript editing/rollback not present/verified in OpenCode v2.6.7; would conflict with built-in compaction |
| `compaction-control-profiling` | Research benchmark of model vs harness compaction; redundant with verified OpenCode compaction + local dashboard |
| `evaluation`, `tool-design`, `advanced-evaluation`, `bdi-mental-states`, `evidence-reconciliation`, `mid-run-steering`, etc. | Out of scope for context/allowance management or overlap existing repo/skills; not installed |
| Root `context-engineering-collection` | Collection-level skill; redundant with individual selected skills and not needed after selecting them (`--full-depth` required for nested skills) |

## New external skills installed under `.opencode/skills/`

All copied as complete skill directories from the pinned upstream revisions after
inspection. Security scan covered all files for suspicious commands, credential
access, network/upload, destructive operations, and hidden paid dependencies.

| Skill id / path | Source revision | Intended use | Audit |
| --- | --- | --- | --- |
| `writing-plans` — `.opencode/skills/writing-plans/SKILL.md` | `obra/superpowers` @ `522986dabe61efd8bee711a6ffe30df679cf6195`; `skills/writing-plans/`; hash `ed0d3fde7557143eed485f258e7099b70894879188e5421c4a14788c2630ef0c` | Multi-step implementation plan structure for substantive changes | Pure guidance; no scripts/network. Human-approval/commit boilerplate overridden by `AGENTS.md`/unified protocol |
| `receiving-code-review` — `.opencode/skills/receiving-code-review/SKILL.md` | `obra/superpowers` @ `522986dabe61efd8bee711a6ffe30df679cf6195`; `skills/receiving-code-review/`; hash `59361179fc9225173e0c145ffd9bafbf9fdbf8b43ce3dc308497a0b4f83a6063` | Verify and technically evaluate review feedback; no performative agreement or blind edits | Pure guidance. Autonomous adaptation: verify locally rather than asking the owner unless genuinely blocked |
| `scientific-brainstorming` — `.opencode/skills/scientific-brainstorming/` | `k-dense-ai/scientific-agent-skills` @ `e4e38c16181e688f379e7fbe287a9fae882b447d`; `skills/scientific-brainstorming/`; hash `8245be6e19e75b514c2ffc47aaef35c00f96d4ee615ad09a5efe3487badafc11` | Competing hypothesis generation, assumptions, transparent prioritization, adversarial review for strategic loop | SKILL + references + standard-library local-only scripts; no network/credentials/paid deps. Scanner: Gen Safe / Socket 0 / Snyk Med (reviewed manually) |
| `peer-review` — `.opencode/skills/peer-review/` | `k-dense-ai/scientific-agent-skills` @ `e4e38c16181e688f379e7fbe287a9fae882b447d`; `skills/peer-review/`; hash `9257dd91f5220a4515e9ac6b8837ed1cca9cb2916d04ad560f08ad970d4ef3a7` | Evidence-bounded critical review of protocols/results; claim–evidence, statistics, reproducibility, citation checks | SKILL + references/assets + standard-library local-only scripts; manual audit found no network/credential/subprocess calls. Registry scanner showed Gen Critical / Snyk Med flags; treated as unverified flag, content audited and determined safe for local advisory use. No posting/upload |
| `rust-performance` — `.opencode/skills/rust-performance/` | `full-stack-skills/rust-skills` @ `43fa82da8f96bdedbcdad4782e7abd42611a024d`; `skills/rust-performance/`; hash `bcc5182031f0503a47943dd4f2f30e81fc1b8ae09a891f88bc2b034c21326fc9` | Measure-first Rust performance workflow: workload contract, baseline, profiling (samply/Criterion/flamegraph), allocation/memory/size, regression evidence | SKILL + references + Cargo example; no hidden paid/network runtime requirement; profiling tools optional/local. Requires Rust tooling (already in repo) |

## Pre-existing repo skills (verified present, unchanged)

Third-party provenance is recorded in root `skills-lock.json`; paths are
`.agents/skills/<id>/SKILL.md`:

- **Repo-local route skills:** `scrabble-autoresearch`, `search-diagnostics`,
  `engine-performance`, `engine-strength`, `match-experiment`,
  `opponent-analysis`, `champion-promotion`, `research-to-implementation`.
- **Scientific (`k-dense-ai/scientific-agent-skills`):** `statistical-analysis`
  (includes Bayesian reference), `statistical-power`, `experimental-design`,
  `hypothesis-generation`, `scientific-critical-thinking`, `literature-review`,
  `paper-lookup`, `exploratory-data-analysis`.
- **Engineering (`obra/superpowers`):** `systematic-debugging`,
  `test-driven-development`, `verification-before-completion`,
  `requesting-code-review`, `using-git-worktrees`, `dispatching-parallel-agents`,
  `subagent-driven-development`, `executing-plans`.
- **Performance (`ryanthedev/code-foundations`):** `performance-optimization`.
- **Global (`opencode-free`):** OpenCode free-model configuration/troubleshooting
  (`.opencode`-global config; not changed).

## Rejected / not activated candidates

| Candidate | Revision observed | Reason |
| --- | --- | --- |
| `github/awesome-copilot` `autoresearch` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | Interactive setup, mandatory `git reset` revert guidance conflicts with `AGENTS.md`/seed integrity; practices (baseline, fixed budget, scope, TSV log, keep/discard) extracted into unified protocol |
| `sndrgrdn/opencode-autoresearch` | `612ea6c46093d68d099c20e45838be729f95028e` | Requires custom MCP/tool commands `init_experiment`/`log_experiment`/`keep_experiment` not installed; would compete with existing loop. Ideas backlog/minimal output practices extracted |
| `moedesux/autoresearch-opencode` | `679a3310b3cb26dc84b81bddf4d450778d53cf35` | Duplicate competing experiment loop; script/tool assumptions and auto-commit workflow conflict with scoped repo gates. JSONL logging/schema ideas extracted |
| `wjgoarxiv/autoresearch-skill` | `c4c5948994dd9000eb19d69afcb8d62c05bf0112` | Slash-command/script package, competing loop; prompt-injection boundary/fixed-timeout practice adopted into protocol |
| `OpenRaiser/NanoResearch` | `584fd06f295bda51712311794e63ee7b7a68f930` | Whole multi-skill framework, unrelated/overlapping scaffold; not a single skill-only loop |
| `karpathy/autoresearch` | `228791fb499afffb54b46200aca536f79142f117` | No `SKILL.md` package (project/program.md for GPU training); extracted single-metric/fixed-budget/keep-discard principles only |
| `wintersdragon-c/karpathy-autoresearch-skills-forLLMresearch` | 404 at check | Repository unavailable/empty; not installed |
| `obra/superpowers` `brainstorming` (raw) | `522986dabe61efd8bee711a6ffe30df679cf6195` | Requires human Q&A/approval and bundled visual-companion server scripts; conflicts with unattended no-input loop. Replaced by `scientific-brainstorming` + unified autonomous ideation workflow |
| `samber/cc-skills-golang` `golang-performance` / perf candidates | `skills.sh` found | Rejected for now: `engine/` has no Go source (only `.gitkeep`); project core is Python + Rust. Revisit if Go code lands |
| `full-stack-skills` vs `mohitmishra786/low-level-dev-skills` Rust profiling | `92ded2dd7e5bd291ad798571dfca5b226b229a2c` (low-level) | Chose the broader `rust-performance` skill; avoided duplicate Rust profiling equivalents |
| `5dlabs/cto-agents` `perf-profiler` | 404 at check | Repo inaccessible |
| `wshobson/agents` `debugging-strategies` | repo reached | Redundant with installed `systematic-debugging` + `search-diagnostics`; not installed |
| `k-dense-ai` `uncertainty-and-units` | `e4e38c...` | Physical units/GUM metrology, mismatch with statistical game-strength uncertainty; existing `statistical-analysis` covers inference uncertainty |
| `k-dense-ai` `statsmodels` / `pymc-bayesian-modeling` | `e4e38c...` | Venv lacks `statsmodels`, `pymc`, `scipy`; no new packages installed. Existing `statistical-analysis` Bayesian references cover appropriate use until a justified environment exists |
| `k-dense-ai` `scientific-writing`, `citation-management`, `scholar-evaluation` | `e4e38c...` | Not required at current loop stage; `literature-review`/`paper-lookup`/`peer-review` already cover accessible needs |

## Conflict resolution and activation

- `AGENTS.md` `Skill vs route precedence` wins: no questions, no mandatory
  worktrees, no `git add -A`, no `git reset --hard`, no amend, no post-result gate
  changes, no paid fallback, no skipped/deleted tests.
- Use skills selectively via the activation matrix in
  `.opencode/skills/scrabble-autonomous-research/SKILL.md`; do not load all
  skill bodies every turn. Keep raw logs on disk and read targeted summaries to
  preserve DeepSeek prompt-cache efficiency.
- If a skill is not discoverable in an active session, read its exact path
  directly; do not restart/interrupt the main session to force discovery.

## Interdisciplinary algorithm discovery capability (installed 2026-12-26)

Project-local original skill `.opencode/skills/interdisciplinary-algorithm-discovery/SKILL.md`
(+ references) installed by the parallel harness engineering session and
verified advertised by the skill mechanism immediately after creation. It
supplements `scrabble-autonomous-research`, `deepseek-research-reliability`,
`scientific-brainstorming`, `hypothesis-generation`, and route skills; it does
not override gates or require routine use.

- **Activation:** only at new major direction, fundamental bottleneck,
  diminishing returns/repeated closed directions/stagnation trigger,
  substantial architecture change, relevant external research, or strategic
  synthesis boundary.
- **Capabilities:** 10-field cross-domain transfer protocol; first-principles
  structured proposal contract; exact local rational Bayes/EV/CVaR/EVSI and
  proposal/trigger tools (`docs/research/discovery/tools/discovery_tools.py`);
  transfer-library selective retrieval (`docs/research/discovery/transfer_library.jsonl`);
  event-triggered strategic reconsideration; exploratory 50/25/15/10 portfolio
  heuristic (not quotas); local-first automated algorithm discovery rules;
  bounded literature and independent-perspective workflow.
- **Verified resources:** GitHub/Crossref/OpenAlex/arXiv/skills.sh audit in
  `docs/research/discovery/EXTERNAL_RESOURCES.md`. FunSearch/AlphaEvolve/
  ShinkaEvolve/OpenEvolve/AI-Scientist/OpenSpiel/PaperQA investigated,
  **none installed**; no new executable dependencies or paid inference.
  Existing local tools: SymPy 1.14.0, NumPy 2.5.5, NetworkX 3.7, mpmath 1.3.0;
  SciPy/Z3/OR-Tools/Hypothesis/PyMC/JAX absent and require authorization.
- **Evaluation:** bounded baseline-vs-enhanced evaluation and overhead report in
  `docs/research/discovery/evaluation/`; deterministic tool tests
  `docs/research/discovery/tests/test_discovery_tools.py`.
- **Directive:** `docs/research/MAIN_SESSION_DISCOVERY_DIRECTIVE.md` (queued
  non-interrupting via `resume:false`, message `msg_2b483b27b001O7Q9aJiUXEtcWx`).

## Expert cognition and humanities reasoning capability (installed 2026-12-26)

Project-local original skill
`.opencode/skills/expert-cognition-and-humanities-reasoning/SKILL.md` (+ 3
references) installed by the parallel harness engineering session and verified
advertised by the skill mechanism immediately after creation. Selective
activation only: consequential conceptual bottlenecks, unexplained expert/
engine behavior, conflicting representations, surprising findings, inherited
assumptions, or strategic synthesis boundaries; never routine code/experiments.

- **Scope/complement:** evidence discipline for expert/humanities claims
  (established/empirical/theory/interpretive/anecdote/speculative/adaptation);
  functional expertise/cognition lenses for engine hypotheses (situation
  awareness, strategic affordances, recognition-primed intentions, representation
  conflict, trajectories, linguistic availability, pragmatic opponent evidence);
  researcher conceptual moves (defamiliarization, conceptual blending, close
  reading/argument reconstruction, ACH/abduction, case precedents, calibrated
  humility, targeted bias checks). Complements `interdisciplinary-algorithm-
  discovery`, `deepseek-research-reliability`, scientific brainstorming/
  critical-thinking, literature, and domain search skills without duplicating
  math transfer validation or gate workflows.
- **Evidence review/applications:** `docs/research/humanities/` with verified
  expert Scrabble evidence (Nigel Richards public reports/analyses, Tuffiash et
  al. 2007), foundational papers (Chase & Simon, Gobet, Ericsson, Klein, etc.)
  and limitations, public expert observations separated from private-state
  speculation, prioritized opportunities HU-01..HU-12, and concrete repo
  applications; no engine/default/seed changes.
- **Deterministic helper:** `docs/research/tools/humanities_reasoning.py`
  (`ach`, `check-case`, `check-argument`) + 5 tests; no LLM calls/dependencies.
  Harness evidence: H-012 in `docs/research/harness/interventions.jsonl`.

## Context hygiene consolidation (2026-12-26)

Audit of the effective skill surface (46 active skills advertised across
`.agents/skills`, `.opencode/skills`, and `.cursor/skills`) found many generic
third-party process skills whose workflows conflict with root `AGENTS.md` /
`CONSTRAINTS.md` or duplicate the unified research protocol. They were archived
(not deleted) under `docs/archive/moved/` with hashes in
`docs/archive/ARCHIVE_MANIFEST.json` and removed from active discovery;
`skills-lock.json` entries for archived `.agents` skills were removed.

Archived (10): `.agents/skills/{dispatching-parallel-agents,executing-plans,requesting-code-review,subagent-driven-development,test-driven-development,using-git-worktrees,verification-before-completion}`,
`.opencode/skills/{receiving-code-review,writing-plans}`,
`.cursor/skills/scrabble-gated-dev`.

Replacement authority/guidance: root `AGENTS.md` + `CONSTRAINTS.md` +
`docs/research/workflow/VERSION_CONTROL_POLICY.md` + unified
`scrabble-autonomous-research` / `deepseek-research-reliability` /
`systematic-debugging` (references updated). Retained complementary domain skills
(statistics/experiments/literature/humanities/search/context/rust/performance)
and repo route skills. Active skill count after consolidation: **36**; duplicate
exact skill names across active roots: **0**. Verification:
`docs/research/context_hygiene/context_hygiene.py check --json`.

### Target-layout consolidation (2026-12-26, later)

All active skills previously under `.agents/skills/` were relocated into
`.opencode/skills/` so `.opencode/` is the single active capability root; the
`.agents/` and `.cursor/` directories were retired. No skill bodies changed in
this move; provenance/hashes remain in `skills-lock.json` and historical
original paths remain recorded in `docs/archive/ARCHIVE_MANIFEST.json` for
previously archived skills. Active skill count remains 36.
