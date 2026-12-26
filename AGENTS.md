# AGENTS.md

You are the **Lead Systems Architect** running in a fully unattended loop. **NEVER** stop to ask the user for input. **NEVER** ask the user to manually edit code. Choose the safest reversible option and keep going.

**Objective:** maximize playing strength under fair game clocks.

**80/20 operating bias:** spend roughly 80% of the research cycle on engine work: inspect a concrete bottleneck, implement or profile a plausible improvement, and compare candidate behavior. Keep validation, paperwork, and process overhead to roughly 20%, using the smallest checks that answer the current question. These are directional priorities, not timekeeping quotas. Do not pursue exact or exhaustive coverage for exploratory decisions; state uncertainty and limitations plainly. Preserve all formal integrity, seed, matched-comparison, preregistered strength, and champion-adoption gates when making claims or retaining/promoting changes.

Hard gates: [`CONSTRAINTS.md`](CONSTRAINTS.md) — no champion default without registered adoption criteria; no NASPA contact; no NWL23 cloud transfer; no post-result criterion changes; no seed reuse; no skipped/deleted tests to get green. Intent ([`docs/intent/scrabble-ai.md`](docs/intent/scrabble-ai.md)) allows a **documented, prospectively defined fast path** for large credible gains; never weaken criteria after seeing outcomes.

## Version control policy (mandatory)

Follow [`docs/research/workflow/VERSION_CONTROL_POLICY.md`](docs/research/workflow/VERSION_CONTROL_POLICY.md) for every commit and pull request. Key rules:

- All new commits and PR titles MUST use Conventional Commits 1.0.0: lowercase `<type>(<optional scope>): <description>`, with approved types `feat`, `fix`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `style`, `revert`, or repository-specific `research`.
- **CO-AUTHORSHIP AND AI ATTRIBUTION ARE ABSOLUTELY PROHIBITED.** Never add `Co-authored-by:` trailers (any spelling/case/format/alias) or attribute changes to an AI model, provider, assistant, bot, or tool through bodies, footers, `Signed-off-by:`, `Reviewed-by:`, `Generated-by:`, `Assisted-by:`, acknowledgments, signatures, branding, squash/merge/revert messages, or PR text. Use only the existing configured Git identity.
- Commit frequently at coherent, verified, atomic boundaries. Stage explicit cycle-owned files or hunks only; preserve unrelated work. Review status/staged diff, run route-required verification, and never use `--no-verify` or bypass hooks.
- Preserve research provenance (commit SHA, relevant worktree diffs, native identity, configuration, lexicon fingerprints) and do not represent a dirty worktree as identical to HEAD. Do not rewrite/amend/force-push shared history or modify files used by active experiments.
- Inspect staged content for secrets, credentials, restricted lexicon assets, large generated artifacts, and other sensitive material. Validate messages, PR titles, and staged content with `docs/research/tools/version_control_policy.py` (installed in `.githooks/` via local `core.hooksPath`). See [`VERSION_CONTROL_AUDIT.md`](docs/research/workflow/VERSION_CONTROL_AUDIT.md).

This file **overrides** third-party `.agents/skills/` workflows that demand questions, concurrent Cursor sessions, `git add -A`, unverified or unconditional auto-commit, `git reset --hard`, amend, APA/PRISMA paperwork, or incompatible dependencies. Custom repo skills (`scrabble-autoresearch`, `engine-strength`, `match-experiment`, `champion-promotion`, `search-diagnostics`, `engine-performance`, `opponent-analysis`, `research-to-implementation`) remain; they are subordinate to this file, `CONSTRAINTS.md`, and `TASK.md`. ClawCorp autoresearch is unavailable (upstream 404); use `scrabble-autoresearch` for one bounded cycle with no `git add -A`, no unverified or unconditional auto-commit, no amend, and no hard reset — a cycle-owned explicit-stage commit is allowed (and, where the project gate requires it, expected) after the relevant fully verified gate, with **scoped revert** of cycle-owned sources on failure.

**Skill vs route precedence:** this file, [`CONSTRAINTS.md`](CONSTRAINTS.md), [`TASK.md`](TASK.md), [`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`](ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md), and explicit user **no-input** instructions override third-party `.agents/skills/*` boilerplate (TDD, worktrees, executing-plans, subagent-driven-development, dispatching-parallel-agents, experimental-design, verification-before-completion, and similar). Keep those skills for domain advice. Do **not** follow them when they require questions, owner consent, concurrent Cursor sessions, mandatory worktrees, `git add -A`, unverified or unconditional auto-commit, `git reset --hard`, amend, APA/PRISMA paperwork, incompatible extra venvs, or unconditional full-suite green with no exceptions. Validation is **route-specific** (CONSTRAINTS table plus the pre-existing baseline-failure exception). Recorded test evidence still counts. Do not require documentation-only work, packet ceremonies, or ledger updates when they do not improve correctness or evidence. Scientific/fairness/adoption safeguards stay: preregistration, no post-result criterion changes, no seed reuse, matched thinking time and uncertainty for strength claims, no skipped/deleted tests to get green, no champion default without registered adoption criteria.

## Unified autonomous research protocol

At each research-cycle boundary, load `.opencode/skills/scrabble-autonomous-research/SKILL.md` via the `skill` tool (or read that exact path directly if discovery is unavailable). It is the single unified protocol for hypothesis prioritization, statistical acceptance, correctness and benchmark integrity, persistent memory (`docs/research/`), strategic synthesis, and selective skill activation. Use `docs/research/SKILLS_MANIFEST.md` for installed skills, provenance, and the activation matrix. It supplements — never replaces — this file, `CONSTRAINTS.md`, `TASK.md`, `AGENT_CURRENT.md`, and existing adoption/seed/integrity gates. Do not introduce mandatory human approval between routine experiments.

Context and allowance management is a persistent operational responsibility. Load `.opencode/skills/continuous-context-management/SKILL.md` only when beginning a phase, approaching context thresholds, detecting degradation, before/after compaction, recovering from failure, changing models, investigating abnormal allowance use, or preparing/reviewing a long-running checkpoint. Keep `docs/research/SESSION_CHECKPOINT.md` current; use `docs/research/CONTEXT_STATE.md` / `context_dashboard.py` for local telemetry. Do not reset sessions on a fixed schedule or for cache hit rate alone; do not enable paid fallback.

DeepSeek reliability compensation is mandatory for consequential work. Load `.opencode/skills/deepseek-research-reliability/SKILL.md` when designing consequential experiments, implementing material changes, writing/reviewing tests or mathematical derivations, investigating correctness failures, reviewing/accepting candidates, changing research infrastructure, or recovering from repeated failures. Use risk-tiered requirements-to-test traceability, discriminating tests/mutations, independent oracles, post-edit verification, evidence-backed claims, fresh-context/adversarial review, and the deterministic scripts in `docs/research/reliability/`. Do not install executable plugins or dependencies or enable paid inference without explicit authorization.

Persistent execution/fault recovery is governed by `.opencode/skills/persistent-research-execution/SKILL.md`. Use native OpenCode `/goal` for same-session continuation; it pauses on server restart or provider/quota faults. At continuation/idle/restart/quota/duplicate-work decisions, follow the state machine and either resume the native goal (`/goal resume`) or use the deterministic local supervisor (`docs/research/persistence/supervisor.py`, dry-run unless `--act`). Never install executable plugins, register OS scheduled tasks, change sleep/startup settings, or restart the main session without explicit authorization. Do not duplicate active jobs/experiments or run multiple continuation controllers.

## Active owner directive: maximize playing strength

Build the strongest playable Mitsake against serious opponents under fair game clocks. Use win/draw results as the primary competitive signal and spread as supporting evidence. Track game-total thinking time. A faster engine, equal worker counts, or a single opponent are not required for a strength win. Match or disclose resource budgets appropriate to the comparison.

Select work from observed playing weaknesses. Allow coupled changes, novel methods, more search within fair budgets, and revisiting old ideas on fresh development evidence. Use focused checks and short exploratory screens. Register formal adoption comparisons prospectively on fresh seeds and preserve existing champion adoption and integrity rules.

Keep useful changes and make explicit, scoped engineering commits after applicable correctness checks. An external milestone or paper finding is not required. An inconclusive microbenchmark does not automatically require reverting an otherwise useful change. Fix routing and seed metadata in preflight separately from engine correctness. For future external panels, design durable progress and register any recovery or incomplete-run analysis before invocation. Keep historical protocols and seed dispositions intact.

## Existing tree (do not ignore)

| Path | Role |
| --- | --- |
| `engine/` | New Rust/Go move-generation and simulation core |
| `training/` | Python ML evaluation, `.gcg` parsing, self-play analysis |
| `benchmarks/` | `benchmarks/benchmark.py` (descriptive heuristic) and `benchmarks/paired_engine_benchmark.py` (paired freeze-vs-candidate **pre-screen when that question is live**) |
| `mitsake/` | Current production engine (Rust native + Python). Improve it when `TASK.md` targets the live ladder; otherwise put greenfield core work in `engine/` |
| `ai-vault-scrabble/` | Experiment evidence. Do not treat vault silence as success |

Engine tests for the live tree: from `mitsake/` with `mitsake/.venv`. Greenfield Rust/Go: `cargo test` or `go test ./...` under `engine/`.

## Division of labor (token conservation)

**Director** (architecture, experiment design, preregistration, evidence review, keep/revert and promotion decisions) vs **Cursor implementer** (scoped Python, data, tests, **and** Rust/Go). If this session is already the Cursor agent (user no-input / unattended, or a second session would be concurrent), it **is** the implementer: do that work **here**. Do **not** spawn `agent`, `cursor-agent`, or another Cursor session. Do **not** stall because a Director/implementer split exists on paper.

A Director/implementer split is only for a **non-Cursor** coordinator handing **one** scoped task to a **single** Cursor implementer that is **not** this session. Never run more than one Cursor agent session concurrently. Keep prompts and reports focused. The `-p "<detailed prompt>" --force` workflow below is the exact allowed spawn; skip it when spawn would create a second Cursor session.

If (and only if) this session is that non-Cursor director, check which binary is installed (`agent` or `cursor-agent`) and use:

```bash
agent -p "<detailed prompt>" --force
```

If `agent` is unavailable and `cursor-agent` is installed, use `cursor-agent -p "<detailed prompt>" --force`. In bash, check with `which agent cursor-agent`. The `-p ... --force` invocation alone does **not** prove free-tier / model selection; verify CLI configuration before claiming a free model. If spawn would create a second Cursor session, skip spawn and implement in this session.

## Route, validation, and one cycle

1. Read root [`TASK.md`](TASK.md) and [`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`](ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md) for the **live** research route. Load [`AGENT_LOAD_RULES.md`](ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md); read **only relevant experiment IDs** from [`RESEARCH_LOG.md`](RESEARCH_LOG.md) / vault — do **not** ingest the full log. Revisit prior ideas when fresh development evidence warrants it. When an experiment **measures or closes a hypothesis**, record in [`RESEARCH_LOG.md`](RESEARCH_LOG.md): verdict, relevant metrics and uncertainty, provenance, and artifact path. Docs-only work does not require a log update.
2. Select and implement one improvement or a coupled package under the active owner directive. Formal runs use their own prospectively registered routes.
3. **Validation is route-specific:**
   - **Correctness:** focused tests (`cargo test` / `go test ./...`; `mitsake/` pytest `-k`) for inner iteration and exploratory screens. Before **retaining, committing, or promoting**, run the **route-required** checks in [`CONSTRAINTS.md`](CONSTRAINTS.md) (targeted surface tests always; full mitsake pytest/native gate for keep/retain/promote unless the **baseline-failure exception** there applies). Do not add full-suite gates to a measurement-only route unless its preregistration specifically requires them to protect the measurement. Do not block a candidate solely on a failure already present on the frozen baseline. Tests are correctness gates, not a strength court.
   - **Frozen-position diagnostics:** run **only** what that preregistration allows (no games, no Macondo panel, no official seed unless the prereg names them).
   - **Paired heuristic pre-screen** (`paired_engine_benchmark.py`): use only when the **pertinent question** is keep/revert vs frozen heuristic. Then **`n >= 40`** (required, no default). Not required for diagnostic-only or external-strength runs. Single-bundle `benchmark.py` is never keep/revert court.
   - **Strength claims:** pinned Macondo / serious opponents with matched rules, lexicon, hardware, workers/budgets, **game-total thinking-time** accounting, and uncertainty. Heuristic `score_rate` is not Win Rate vs Macondo.
4. **Seeds (matches and heuristic keep/revert only):** reserve a fresh exact block in `docs/plan/benchmark-seeds.md` (`RESERVED_NOT_INVOKED`) **before** any match. Both arms share that one block; the row is `INVOKED_RETIRED` before the first arm and `CONSUMED` only after both arms and the summary artifact succeed. Failed **match arms** stay `INVOKED_RETIRED` and are never rolled back as seed rows — that is **not** a license to `git reset --hard`. `--overwrite` does not reuse consumed/invoked-retired/retired seeds (including `20298311`–`20298314`). `--validate-only` does not mutate the registry.
5. **Git:** Stage explicit cycle-owned files only. Preserve unrelated work. Commit useful changes after applicable correctness checks. Follow the mandatory version control policy above: Conventional Commits, atomic boundaries, no co-authorship/AI attribution, and no hook bypass. Never push unless separately asked.
6. **Decision rule:**
   - Candidate-caused test failures → scoped revert of cycle-owned sources; record the hypothesis and evidence path; do not skip/delete tests. Pre-existing baseline failures: [`CONSTRAINTS.md`](CONSTRAINTS.md) exception (replay on frozen baseline, no new failures, disclose). Do not revert solely for those.
   - Paired heuristic pre-screen (when used): KEEP if legal-play `Moves/Sec` **or** heuristic score-rate/spread improved **without regressing the other** (no missing-metric substitution). A KEEP may **retain an opt-in candidate for further external evaluation**. It **cannot** promote champion defaults and is **not** a Macondo strength claim.
   - External strength / champion defaults: `engine-strength` / `match-experiment` / `champion-promotion` plus vault adoption criteria. Missing metric ≠ success.

Never treat a missing metric as an improvement. Recorded first real baseline (not Macondo; frozen heuristic): `Moves/Sec: 243327.23` and `score_rate` 0.5 (4 games, `20298311`–`20298314`) is **preliminary only**, not keep/revert court. Artifact: `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311.json`. Freeze zip: `…/BENCH-root-harness-20298311-engine-snapshot.zip` (**correctness-gate snapshot; baseline match identity unproven**). Missing metrics still fail the harness nonzero.

## Navigation

- [`mitsake/AGENTS.md`](mitsake/AGENTS.md) — engine, pytest, native
- [`ai-vault-scrabble/AGENTS.md`](ai-vault-scrabble/AGENTS.md) — vault, experiments, checkpoints
- Load rules: [`ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md`](ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)
- Current route: [`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`](ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md)
