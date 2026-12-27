# Autonomy-first operating-model transition report

**Date:** 2026-12-27. **Status:** implemented and verified; awaiting owner
authorization to begin a fresh development session. **Scope:** harness,
instructions, deterministic support, and verification only — no production
engine algorithms, defaults, seed dispositions, or session state were changed.
**Durable evidence:** `AGENTS.md`, `TASK.md`, `CONSTRAINTS.md`,
`docs/research/SUPPORT_MANIFEST.md`, `docs/research/METHODOLOGY.md`,
`docs/research/tools/harness_support.py`, and
`docs/research/harness/evaluation/autonomy_first_results.json`.

## 1. Most consequential footguns found

Observed (repository facts, tests, or measured surface):

1. **Oversized mandatory bootstrap and duplicated protocols.** The pre-transition
   bootstrap (`AGENTS.md` + `TASK.md` + `AGENT_CURRENT.md` + `CONSTRAINTS.md` +
   `AGENT_LOAD_RULES.md`) was 44,658 bytes. `TASK.md` mixed a fresh task with a
   long closed-experiment and negative-result chronicle; `SESSION_CHECKPOINT.md`
   was 37,823 bytes and treated as required live state; overlapping project
   skills added tens of KB of repeated checklists. This consumed context before
   any engine work and framed old closures as active restrictions.
2. **Research administration performed manually.** Exploration/development
   provenance, record templates, support discovery, and seed lifecycle required
   the developer to remember separate files and edit a 651 KB seed ledger by
   hand. Existing experiment scripts each carried custom ledger-mutation code.
   A naive "next seed = max numeric row + 1" also fails because historical retired
   rows such as `111910001-111910020` sit above the current `2030xxxx` convention;
   the new tool scopes the recommendation to the active official band while
   checking all ranges for overlap.
3. **Scattered support capabilities.** Evidence lookup, math helpers, admission,
   reliability, position lab, context/allowance telemetry, and the support queue
   existed but were discoverable only through long READMEs. One pending request
   (`SCI-INTERFACE-01`) explicitly asked for a per-operation capability manifest.
4. **Historical closures double-counted as method bans.** Although the previous
   stage-aware reform added candidate/cohort language, active `TASK.md`,
   `RESEARCH_STATE.md`, skills, and several "do not retune/closed" passages still
   made prior failed configurations read like a standing prohibition on the
   underlying idea. The new bootstrap presents unresolved opportunities, not a
   stale route.
5. **Persistence/session coupling remains a transition boundary.** The existing
   supervisor reads the old `SESSION_CHECKPOINT.md` for continuation and the
   Windows scheduled task still targets the prior session. It was intentionally
   left untouched because this task does not authorize terminating, launching, or
   retargeting development sessions. The old session remains recoverable.
6. **Proxy and activity metrics can crowd out competitive progress.** Prior
   telemetry measured many tool calls, token/cache volumes, local diagnostics,
   and closed experiments; several locally promising proxies nonetheless failed
   fresh-seed confirmation (M1473/M1474, M1466/M1468, etc.). That is observed
   proxy-transfer failure, not a quantified causal estimate of harness overhead.
   Plausible but unmeasured risks include repeated full-file reads, excessive
   documentation churn, and preference for countable activity over decisive
   engine work.

## 2. Obligations removed, automated, or delegated

- **Removed from bootstrap:** mandatory old diary/negative-result reading,
  large checkpoint reading, preloading all project skills, fixed portfolio
  percentages, mandatory publication-style closeouts, mandatory checkpoints, and
  "one focused cycle"/"do not reopen" blanket rules. The old session checkpoint
  is preserved as history, not deleted or rewritten.
- **Automated through `harness_support.py`:**
  - `brief` — git/branch/dirty state, next official seed, running-job/timing
    status, recent experiments, open support requests, read-next pointers.
  - `snapshot` — git revision/dirty state, local Python/platform environment,
    artifact existence, bytes, and SHA-256.
  - `capture` — auto-generates and validates a lightweight exploration or
    mechanism-development record with provenance and artifact metadata; no
    manual schema/date/revision/environment bookkeeping.
  - `seed-next` / `seed-reserve` / `seed-transition` — deterministic official
    seed lifecycle with `2030xxxx`-band next-free calculation, full-ledger overlap
    checks, legal transitions only, dry-run support, and mandatory existing
    evidence for `CONSUMED`.
  - `capabilities` / `verify` — parses and verifies
    `docs/research/SUPPORT_MANIFEST.md`.
- **Delegated to existing support:** bounded historical evidence/cards and
  `reconsider` guidance, exact math helpers, stage-aware record/proposal
  validation, foundation admission, independent checks, reliability gates,
  position corpus validation, context/allowance audit, and the file-based support
  queue. `SUPPORT_MANIFEST.md` documents 25 operations, marking five genuinely
  partial intents honestly (generic candidate evaluation adapter, cost profiling,
  recoverable-value design, independent review channel, publication preparation).
- **Kept as developer judgment:** research direction, scientific intent,
  causal/mechanistic interpretation, stage declaration, design of probes and
  confirmation criteria, consequential decisions, and production integration
  choices.

## 3. Conflicting instructions resolved

- `AGENTS.md` rewritten as the concise autonomy-first mandate and precedence
  source; it explicitly allows independent agenda, reprioritization, abandonment,
  challenge/reconsideration, alternative architectures, informal/expensive
  exploration, enabling engineering, and support requests while retaining
  essential boundaries.
- `CONSTRAINTS.md` reduced to non-negotiable stage, correctness, authorization,
  seed, public-information, and promotion rules; removed old fixed-panel rows and
  procedural validation ceremony.
- `TASK.md` replaced with a minimal fresh-session bootstrap (current state,
  boundaries, support, evidence-informed opportunities, how to begin) and no
  longer presents stale negative-result chronology as a route.
- `AGENT_CURRENT.md` / `AGENT_LOAD_RULES.md` / `docs/context/README.md` updated
  to use the fresh bootstrap and support manifest; the old checkpoint is
  explicitly historical/recoverable.
- `METHODOLOGY.md` condensed around the four stages, reconsideration, proxies,
  anti-bypass, and automation; still requires strict confirmation/promotion and
  rejects stage misclassification/contamination.
- Skills: `scrabble-autonomous-research` is the single loop;
  `scrabble-autoresearch` reduced to a route alias; `deepseek-research-reliability`
  and `interdisciplinary-algorithm-discovery` condensed to on-demand technical
  guidance; `search-diagnostics` no longer treats closed candidates as bans;
  `research-to-implementation` allows coherent coupled changes;
  `match-experiment` uses the automated seed lifecycle.
- `RESEARCH_ROADMAP.md`, `HYPOTHESES.md`, and discovery `PROTOCOL.md` no longer
  impose fixed cadences or portfolio quotas. Historical `MAIN_SESSION_*` and
  handoff files are marked historical in `docs/research/README.md`; the prior
  stage-aware transition note carries a historical banner.

## 4. Actual enforcement changes

- `docs/research/tools/harness_support.py` (new, stdlib-only): brief,
  capabilities, manifest verification, provenance snapshot, validated record
  capture, and seed ledger lifecycle. It refuses exploration/development capture
  of confirmatory bypass fields and never mutates real seeds during tests.
- `docs/research/tools/tests/test_harness_support.py` (new): 7 isolated
  behavioral tests including overlap, wrong transition, missing evidence, and
  manifest path checks.
- `docs/research/SUPPORT_MANIFEST.md` (new): 25 intent rows with `READY`/`PARTIAL`
  status, exact invocation, output, and limits; `harness_support.py verify`
  checks referenced paths. `scientific_support.py capabilities` now points to
  the manifest and new CLI. Request `SCI-INTERFACE-01` was completed through the
  existing support queue.
- `docs/research/context_hygiene/context_hygiene.py`: tightened active-state
  limits to enforce the smaller bootstrap (TASK ≤10 KB, AGENT_CURRENT ≤5 KB,
  AGENTS ≤12 KB, LOAD_RULES ≤5 KB, combined TASK+CURRENT ≤14 KB) and requires
  references to `METHODOLOGY.md` and `SUPPORT_MANIFEST.md`.
- Existing stage-aware enforcement was preserved and re-tested:
  `reliability_gate.py` lightweight-vs-strict validation, confirmatory
  seed-overlap/contamination rejection, `discovery_tools.py` stage-proportional
  proposal validation, `foundation_guard.py` admission restrictions/rank
  blocking, and seed ledger integrity.
- Added deterministic evaluation
  `docs/research/harness/evaluation/autonomy_first_eval.py` +
  `autonomy_first_results.json` and report
  `AUTONOMY_FIRST_EVALUATION.md`.

## 5. Verification and measured overhead

- Autonomy-first behavioral evaluation: **8/8 cases passed** (exploration
  capture, mechanism reconsideration, bypass rejection, seed lifecycle,
  support discoverability, bounded history, strict confirmation/contamination
  preservation, instruction-surface reduction).
- Isolated test suites: tools **50** (43 existing + 7 new), discovery **37**,
  foundation **13**, context hygiene **6**, workflow **12** — **118 tests pass**;
  `harness_eval.py --out docs/research/harness/evaluation/latest_results.json`
  reports `all_ok=true` including the autonomy evaluation, live retrieval,
  position safety, and context hygiene. `scientific_support.py verify` reports
  0 errors/0 warnings.
- `harness_support.py verify`: **25 operations**, **15 referenced paths**
  verified. `context_hygiene.py check`: `ok=true` with the tighter limits.
- Existing strict verification records remain valid; `reliability_gate.py`
  passes the existing templates/records and rejects injected contamination.
- Measured surface reduction vs pre-transition commit `90426b9c`:
  - five always-read bootstrap documents: 44,658 → 25,594 bytes
    (**−19,064 B, −42.7%**, ~4.8k approximate tokens);
  - seven modified project skills: 74,004 → 31,149 bytes
    (**−42,855 B, −57.9%**; on-demand only).
- No real official seed was reserved or transitioned; no engine/default/evidence
  original was edited; no network, dependency, plugin, paid inference, subagent,
  or session launch/termination occurred.

## 6. Safeguards preserved

Production correctness/regression/native/timing/integration gates, champion
adoption authority, fresh-independent-seed confirmation, forbidden/retired/
consumed seed protection, public-information boundaries, privilege isolation,
restricted-asset/NWL23 locality, VCS/hook policy, historical evidence, active
worktrees, and the old development checkpoint/persistence state remain intact.
Exploration/development freedom still cannot claim strength or consume official
seeds.

## 7. Remaining limitations and blockers

- Verification is fixture-based for workflows; it does not establish increased
  competitive strength, scientific discovery rate, or actual provider-allowance
  savings. No strength claim is made.
- Generic one-click candidate-vs-champion confirmation, cost profiling,
  recoverable-value design, independent review, and publication remain `PARTIAL`
  in the manifest; the developer still supplies scientific design/adapters.
  Four prior support requests (`SCI-ROOTS-01`, `SCI-TEMPO-01`,
  `SCI-TRANSFER-01`, `SCI-VERDICT-01`) remain pending as optional resources.
- The existing persistence scheduler/session was not retargeted or stopped. The
  owner must decide when to pause/retarget it and retire the old session. Launch
  of a fresh development session requires explicit owner authorization.

## 8. Fresh-session bootstrap and recommended launch procedure

**Bootstrap files:** root `AGENTS.md` (auto-loaded mandate),
`TASK.md` (fresh-session bootstrap), `CONSTRAINTS.md` (boundaries),
`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` (concise state),
`docs/research/SUPPORT_MANIFEST.md` (support commands). Optional first command:
`mitsake\.venv\Scripts\python.exe docs\research\tools\harness_support.py brief`.
The old `SESSION_CHECKPOINT.md` is preserved recovery evidence, not a required
read.

**Recommended launch procedure (owner action; not executed here):**

1. Confirm there is no active panel/job and the current session/checkpoint is
   saved. Leave the old session and its worktree artifacts recoverable. Do not
   delete/reset unrelated dirty files.
2. Decide whether to pause or retarget the existing persistence task so it does
   not continue the old session concurrently. Do not run two continuation
   controllers; retarget only with owner authorization.
3. Open a new OpenCode session in `C:\GitHub\scrabble` on branch `develop` using
   the same authorized model/subscription; no paid fallback, plugins, new
   dependencies, or subagents.
4. Send this minimal launch prompt (adapt only if the session UI requires):
   > You are Mitsake's autonomous technical lead. Read `AGENTS.md`, `TASK.md`,
   > `CONSTRAINTS.md`, and `docs/research/SUPPORT_MANIFEST.md`. Run
   > `mitsake\.venv\Scripts\python.exe docs\research\tools\harness_support.py brief`.
   > Choose the most valuable next action, declare its stage, and begin. The old
   > development checkpoint and archive are preserved history, not mandatory
   > instructions. Preserve unrelated dirty files and existing safeguards; do not
   > reset/clean the worktree or change defaults without adoption authority.
5. Keep the old session recoverable until the new session is healthy and
   productive; only then, with owner authorization, pause/retire it and finalize
   persistence for the new session.
6. Report readiness and await that authorization. This transition does not
   launch, resume, or terminate any development session.
