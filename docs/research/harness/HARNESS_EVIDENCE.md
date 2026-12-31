# Harness evidence register

Machine-readable log: `docs/research/harness/interventions.jsonl` (append-only
for future consequential changes). Snapshot: 2026-12-26.

## Summary

| ID | Change | Status | Runtime inference overhead | Local compute overhead | Evidence |
| --- | --- | --- | --- | --- | --- |
| H-001 | Read-only localhost observability dashboard | retained | none (no LLM calls; main not required to poll) | ~3.2% one core, ~40 MB, 3 s browser poll; API ~31 ms | 23 tests + live source checks + DOM/screenshot + 25 s overhead |
| H-002 | Interdisciplinary discovery skill/protocol/tools/transfer library | retained conditionally (trigger-only) | skill ad ~165 est. tokens; directive ~286 one-time; skill ~2.2k tokens when loaded; E2 enhanced used 5–8× token counters | CLI 0.17–0.18 s; no background process | 15 tests; E1 16/16 both; E2 deterministic 10/10 both; judge 11/12 vs 12/12; source audit 4/5 vs 2/2 |
| H-003 | Deterministic evidence / seed-ledger / status retrieval CLI | implemented | zero runtime inference; expected main token reduction when used | index build 8.1 s one core idle; queries 0.2–27 ms avg; index 30 MB | 7 tests + 7 live retrieval checks; ledger 799 chars vs 647,616 B; related M1468 2,199 chars vs 37,456 B |
| H-004 | Persistent public position lab | implemented | zero; compact list; full view on demand | sync ~35 ms; validate ~15 ms; corpus 59 records / 148,776 B | 5 tests; sync 59 records; validate 0 errors; hidden-field rejection verified |
| H-012 | Humanities/expertise skill + ACH/case/argument validation CLI + evidence review/examples | implemented | zero runtime inference; skill ad ~187 est. tokens; body ~2.4k / refs ~1.2–2.7k estimated tokens on demand | stdlib CLI ms-scale; no daemon/deps; tools suite now 17 tests | 5 new tests; 3 repo examples validate; harness_eval all 12 checks (tools 17 + discovery 15 tests) |

All 32 new unit tests (`tools/tests` 17 = 7 evidence + 5 position + 5 humanities; `discovery/tests` 15) passed.
`harness_eval.py` reported `all_ok: true` across 12 checks. No engine source,
seeds, active experiment, model configuration, or main-session prompt was changed.
No dependency, plugin, OS task, or new continuously-running process was added.

## H-001 — Observability dashboard

- **Problem:** no passive live view of current/latest experiment, progress/ETA,
  process attribution, agent state, context/allowance, and collector health.
- **Mechanism:** stdlib localhost `ThreadingHTTPServer` + collectors + vanilla
  dark responsive UI polling `/api/snapshot` every 3 s; read-only endpoints;
  artifact viewer restricted to `docs/research/` and vault experiments; stale
  preservation; secret redaction.
- **Measured overhead (existing):** 3.18% of one CPU core, 40 MB working set /
  26 MB private over 25 s; `/api/snapshot` avg 30.9 ms; `/api/health` avg 1.4 ms.
  Frontend poll only while page open; no inference usage.
- **Evaluation:** 23 isolated tests; live values matched authoritative files
  (M1468 progress count, M1467 latest closeout, supervisor state, process tree);
  headless Chrome rendered current/latest/process/agent sections; secret absent;
  POST/PUT/DELETE/PATCH returned 405; traversal blocked.
- **Uncertainty:** GPU telemetry unavailable; long multi-day overhead not
  re-measured; dashboard auto-start task documented but not registered.
- **Rollback:** `observability/stop_dashboard.ps1` (identity-checked), then remove
  `observability/`.

## H-002 — Interdisciplinary discovery capability layer

- **Problem:** repeated no-advance/closed outcomes with no structured transfer
  contract, deterministic decision-math tooling, or event-triggered
  reconsideration; adding more guidance skills alone is redundant.
- **Mechanism:** project-local
  `.opencode/skills/interdisciplinary-algorithm-discovery/` + `PROTOCOL.md`,
  8-entry `transfer_library.jsonl`, deterministic `discovery_tools.py`
  (`triggers`, `validate-proposal`, `bayes`, `ev`, `evsi`, `transfer-search`),
  and a concise non-interrupting inbox directive.
- **Measured overhead:** skill metadata ~662 chars (~165 estimated tokens
  persistent while advertised); queued directive 1,146 chars (~286 estimated
  tokens one-time); skill body 8,785 chars (~2.2k estimated tokens when loaded);
  references ~1.1–1.4k tokens each on demand; transfer library not loaded
  wholesale (search returns bounded results); tools 0.17–0.18 s.
- **Evaluation results:**
  - E1 known-answer hidden-information/EVSI math: baseline **16/16**, enhanced
    **16/16**; no measured benefit on this simple task.
  - E2 transfer proposal: both **10/10** deterministic structure checks; source
    authenticity baseline 4/5 verified (one wrong arXiv ID), enhanced 2/2;
    blinded LLM judge P=11/12, Q=12/12; Q had stronger falsification/control
    design, judge flagged caveats for both.
  - Enhanced E2 used substantially more raw processed token counters (~5–8×
    baseline, largely cached input/tool reads) and ~25% more output. Therefore
    activation is limited to stagnation/new-direction/synthesis boundaries.
  - Trigger scan on current register fired five stagnation signals (0 accepted
    in last 10 evaluated records, 5 consecutive no-advance, repeated
    screen-confirmation failures, repeated closed directions, diagnostic drift).
- **Uncertainty:** n=1 per evaluation cell, harness-authored tasks, single judge,
  downstream strength effect unmeasured.
- **Rollback:** remove `.opencode/skills/interdisciplinary-algorithm-discovery/`,
  `docs/research/discovery/`, and `docs/research/MAIN_SESSION_DISCOVERY_DIRECTIVE.md`.
  A queued inbox message cannot be unsent but changes no model/state and can be
  ignored. All gates unchanged.

## H-003 — Evidence, seed-ledger, and status retrieval CLI

- **Problem evidence:** main-session trace over 1,416 tool parts: 351 shell
  `Get-Content` commands, 79 `benchmark-seeds.md` references (647 KB file), 126
  research-log/checkpoint references, 150 per-experiment `panel_tools` calls, 95
  heredocs, 4.48M characters of tool output; manual/ad hoc retrieval repeated.
- **Mechanism:** `docs/research/tools/research_evidence.py` builds a local
  SQLite FTS5 index from existing authoritative artifacts (5,332 docs, 181
  ledger rows; no manual duplicate records), exposes:
  - `search QUERY [--kind --experiment --status]` — ranked evidence + snippet +
    path/doc_id/journal provenance;
  - `related M####` — compact experiment card: hypothesis/outcome/metrics,
    artifacts, seed rows, reliability records, matching transfer rows, related
    experiments, warnings;
  - `closed TOPIC` — closed/pending route lookup before proposing a new one;
  - `ledger --experiment M#### | --seed N | --status X` — read-only seed rows;
  - `status` — active job/running arms/progress + `timing_sensitive_active`
    advisory;
  - `stats`, `build`.
- **Measured overhead:** generated index 30,195,712 bytes for 5,332 docs; build
  8.1 s on one core at idle priority (call only when needed; queries use the
  existing DB). Average local query time: search 3.41 ms, related M1468 27.44 ms
  (first load; subsequent ~3 ms), closed 14.8 ms, ledger 0.17 ms; status reads
  only recent progress files. No runtime LLM calls.
- **Evaluation:** 7 isolated fixture tests (build/parse issues, search + filters
  + provenance, related card, closed excludes accepted, ledger filters, status
  advisory, CLI). Live known-answer checks all passed: paired sampling found
  M1466/M1468; opponent-leave utility found M1451/M1460; Pareto found M1472;
  related M1468 returned no_advance, 7 artifacts, 2 seed rows, reliability, T02
  transfer, related experiments; closed depth-2 returned M1471/M1469; ledger
  M1472 returned 3 rows and seed 20304312 mapped to M1472. Compactness:
  - M1472 ledger query: **799 chars** vs **647,616-byte** seed ledger;
  - related M1468: **2,199 chars** vs **37,456 bytes** of directly relevant
    register/results/preregistration/summary files (measured against those files
    plus full EXPERIMENTS.jsonl; conservative because full register is shared).
- **Uncertainty:** index is a cache; refresh after new artifacts (`build` or
  `--refresh`); 30 MB local DB; relevance is deterministic SQLite bm25, not
  semantic; script index covers filenames/paths only; adoption/token savings in
  main session require follow-up measurement.
- **Rollback:** delete `docs/research/tools/research_evidence.py`,
  `docs/research/tools/tests/test_research_evidence.py`, and generated
  `docs/research/tools/index/`; no source artifact is modified by queries.

## H-004 — Public position laboratory

- **Problem:** public positions existed in six heterogeneous frozen files with
  inconsistent splits/schemas and mixed recorded outcomes/roots; no single safe
  manifest/list/show interface.
- **Mechanism:** `docs/research/tools/position_lab.py` imports only verified
  public sources into `docs/research/position_lab/positions.jsonl`, preserves
  provenance, allowlists public_view fields, rejects hidden/unknown keys,
  normalizes splits (`exploratory`, `validation`, `heldout`), tags phase and
  categories, hashes views, detects cross-split duplicate views; commands
  `sync`, `add`, `validate`, `list`, `show`, `stats`.
- **Live seeded corpus:** 59 records (148,776 B): **43 exploratory, 16 heldout,
  0 validation**; 32 opening, 6 midgame, 4 low_bag, 17 endgame; categories
  include endgame/opening/midgame/low_bag/loss/control/etc.; 0 sync conflicts,
  0 rejected, 0 validation errors/warnings, 0 cross-split duplicates. Recorded
  actions/roots from source files are not copied (tested).
- **Overhead:** sync ~34.6 ms, validate ~14.5 ms, stats ~0.1 ms; no inference.
- **Evaluation:** 5 isolated tests (normalization/splits/categories, outcome
  label omission, idempotent sync, hidden/unknown field rejection, split-leakage
  detection, CLI) + live sync/validate + harness_eval checks (all pass).
- **Uncertainty:** only existing verified positions (59); validation split
  supported but empty; no automatic mining of tactical/defensive/disagreement
  positions yet; no engine evaluation attached; adding positions requires
  verified public_view inputs.
- **Rollback:** delete `docs/research/position_lab/`,
  `docs/research/tools/position_lab.py`, and
  `docs/research/tools/tests/test_position_lab.py`; source artifacts unchanged.

## H-012 — Expert cognition and humanities reasoning layer

- **Problem:** existing scientific/reliability/discovery skills lacked evidence
  discipline for expert/humanities claims, functional expertise/cognition
  lenses, and structured methods for competing explanations/interpretive
  ambiguity; risk of anthropomorphism, expert worship, premature closure, or
  novelty-only metaphors.
- **Mechanism:** selective project-local skill
  `.opencode/skills/expert-cognition-and-humanities-reasoning/` (SKILL + 3
  references), `docs/research/humanities/` evidence review + applications +
  3 example JSONs, deterministic `docs/research/tools/humanities_reasoning.py`
  (`ach`, `check-case`, `check-argument`), and 5 tests.
- **Overhead:** zero runtime inference; skill advertisement 751 chars (~187
  estimated tokens) while advertised; skill body ~2,368 estimated tokens/refs
  ~1,211–2,713 on demand; local stdlib CLI ms-scale; no dependency/daemon.
- **Evaluation:** 5 new tests pass; 3 real repo/public-evidence examples validate
  (`ach` M1466/M1468: H4/H2/H3 0-inconsistency survivors vs H1/H5 1 each,
  illustrative not probabilistic; argument M1464→M1465 `ok=True`; case
  PERNOCTATED `ok=True`); harness_eval 12/12 checks all_ok with 17 tools tests +
  15 discovery tests. No engine or downstream strength claim.
- **Uncertainty:** ratings subjective; public expert data mostly secondary/
  anecdotal except Tuffiash et al. 2007; no raw Nigel corpus analyzed; no
  measured main-agent outcome improvement; trigger-only activation needed to
  control verbosity/overhead.
- **Rollback:** remove `.opencode/skills/expert-cognition-and-humanities-reasoning/`,
  `docs/research/humanities/`, `docs/research/tools/humanities_reasoning.py` and
  its test; append rollback record to `interventions.jsonl`; no engine or
  research artifacts modified by the tools.

## Changes to existing skills / removals / consolidation

- No skill removed or rewritten; no dependency installed; no duplicate racing
  framework added. Existing 44-skill inventory and overlap findings remain as
  documented in `docs/research/discovery/CAPABILITY_AUDIT.md`.
- New reusable harness docs/tools live under `docs/research/harness/`,
  `docs/research/tools/`, and `docs/research/position_lab/`; full prioritized
  backlog and remaining dependencies in `docs/research/harness/CAPABILITY_BACKLOG.md`.

## Evaluation assets

- `docs/research/harness/evaluation/harness_eval.py` + `latest_results.json`
  (this pass; 12 checks, all pass).
- Existing: `docs/research/reliability/benchmark_cases.json` +
  `score_reliability_benchmark.py`, `docs/research/discovery/evaluation/`
  (16/16 math, 10/10 transfer checks, judge scores), persistence/supervisor mocks,
  observability tests, discovery/tools unit tests.

## Next recommendations

See `CAPABILITY_BACKLOG.md` §3/§6: H-005 shared panel toolkit (preserve frozen
scripts), H-006 counterexample miner on top of position lab, H-007 opponent
behavioral fingerprint CLI, H-008 event-driven wait helper only if polling
persists, and H-010 dependency requests only with concrete mathematical need.


## H-013 - Research integrity foundation enforcement

- **Problem:** The main-owned remediation register existed, but there was no
  machine-readable authoritative production/comparator identity separation
  (F-032), no fail-closed semantic quantity/evidence contracts, no
  dependency-keyed admission cache, no independent tiny-probe suite, and no
  foundation health/ROI/capability view. Dirty worktree and stale native
  extension could be confused with production state.
- **Mechanism:** `docs/research/foundation/` adds stdlib-only `contracts.py`,
  `foundation_guard.py`, `foundation_checks.py`, 12 isolated tests, and
  derived manifests: authoritative identities (historical champion vs M1425
  comparator vs current dirty snapshot, F-032 divergence declared),
  semantic contracts/evidence ladder, provenance/contamination and early
  falsification admission checks, dependency-keyed verification record
  reuse/invalidation, clock/seed/restriction/blocker/regression protection,
  independent validators + 5 tiny live probes, health without composite score,
  ROI, static complexity scan, capability/dependency index. Observability adds
  `FoundationHealthCollector` + **Foundation health** tab + 3 tests.
  Main-owned `REMEDIATION_REGISTER.json`/`remediation_gate.py` remain
  read-only and untouched.
- **Overhead:** zero inference; warm medians identity check 0.48 s, health
  0.003 s (disk manifest) / 0.98 s (with identity), scan 0.06 s, capability
  index 0.002 s, 12 tests 3.67 s, 5 live probes 0.53 s; dashboard collector
  60 s interval, no separate process.
- **Evaluation:** 12 foundation tests pass; live probes all pass; harness_eval
  now includes foundation suite (53 tests, all_ok=true); observability 26 tests
  pass; live dashboard `/api/health` ok and `/api/snapshot` shows foundation
  counts/identity/alerts with Foundation tab served.
- **Live state:** zero verified/zero failed/11 unknown remediation items;
  4 open production release blockers; 3 active restrictions; identity status
  `dirty_worktree_unverified_native_binary_stale` with zero component drift;
  5 pass tiny-probe records; scan finds duplicate panel tools, stale native
  binary, open blockers, declared divergence, dated registry.
- **Uncertainty:** no production/strength claim; items remain open and
  main-owned; static scan/ROI are descriptive; formal gates unchanged.
- **Rollback:** remove harness-owned foundation files/tests/manifests and
  observability foundation additions; leave main register/gate and engine
  files untouched.


## H-014 - Context hygiene, instruction integrity, and knowledge decontamination

- **Problem:** Audit confirmed stale duplicate nested agent state, outdated
  ENABLE-era limitations, champion/comparator prose ambiguity, oversized stale
  TASK+AGENT_CURRENT (337,940 B), obsolete/conflicting root instructions and
  workflow skills (46 advertised), stale supporting tasks/generated summaries,
  and lacked deterministic untrusted-content guard/restore mapping.
- **Mechanism:** `docs/research/context_hygiene/` adds policy, register,
  stdlib check/restore CLI, and 6 isolated tests; byte-exact archive under
  `docs/archive/` (59 entries, 706,034 B) with hash manifest + restore;
  authority docs (`AGENTS.md`, `TASK.md`, `AGENT_CURRENT.md`, limitations,
  champion, load rules, nested/Cursor rules, context map) reconciled/slimmed;
  duplicate nested vault tree + 10 redundant process skills moved to archive;
  stale tasks/derived overlays clearly marked historical/supporting; existing
  foundation/position/seed controls retained. Wired into `harness_eval.py` and
  foundation capability index.
- **Overhead:** zero inference; active TASK+AGENT_CURRENT ~5.9 KB vs 337,940 B
  (~98.3% reduction); active skills 46 -> 36; check ~0.1 s; tests ~0.85 s.
- **Evaluation:** 6 context-hygiene tests pass; live check ok (archive hashes,
  links/authority phrases, no duplicate state/mojibake/stale markers, no
  archived skill resurrection/refs, untrusted scan 0 findings); archived skill
  IDs confirmed no longer advertised; harness_eval includes suites/check.
- **Uncertainty:** engine remediation/blockers remain main-owned; historical
  evidence/negative/retired records preserved; scanner secondary to authority
  separation; no session reset; future drift caught by deterministic check.
- **Rollback:** explicit verified restore from archive manifest; remove new
  tooling/integration; no engine/research evidence deleted.


## H-015 - Target repository layout alignment

- **Change:** moved canonical archive from `docs/context/archive` to
  `docs/archive`; relocated historical `tasks/`, `reports/`, `rl_tasks/`,
  `codex_usage_report/`, and 25 unreferenced root historical notes/scripts into
  `docs/archive` with SHA-256 manifest entries; moved 18 active `.agents` skills
  into `.opencode/skills` and retired `.agents`/`.cursor` (pre-hygiene Cursor
  originals archived); rewrote `docs/intent/scrabble-ai.md` to current
  objective/gates and archived the old snapshot.
- **Retained:** `docs/plan` (active seed ledger/mission/gap matrix), `docs/context`
  (active navigation/catalogs), `docs/spec` (historical reference) because live
  tools or historical records reference them; main engine/research files untouched.
- **Verification:** context check ok (128 hash-verified archive entries, 36
  active skills under `.opencode/skills` only, 0 archived refs, 0 injection
  findings across 21 active untrusted/generated docs); 6 hygiene tests pass;
  harness_eval 13 checks/59 tests all_ok.
- **Rollback:** archive manifest restore tool or git revert; no evidence deleted.


## H-016 - Guarded 30-minute Git synchronization

- **Authorization:** explicit owner authorization for unattended pushes to
  existing `origin` (`https://github.com/akhaled247/mitsake.git`) on designated
  development branch `main` and harness branches `harness/*`; owner retains
  merge control. Policy: `docs/research/workflow/GIT_SYNC_POLICY.md`.
- **Mechanism:** stdlib `git_sync.py` + `git_sync_policy.json`; shared
  `version_control_policy.validate_commits/range` checks messages, attribution,
  restricted paths, secrets, file size; fast-forward-only push of existing
  compliant commits; no stage/commit/pull/merge/rebase/force/worktree mutation;
  existing persistence scheduler wrapper invokes with 1800 s throttle/lock and
  out-of-repo state/log; bounded transient retries; latched stop on
  divergence/policy/auth/hook failures; dashboard collector/card/alerts.
- **Verification:** 9 workflow tests, 9 VCS policy tests, 29 observability tests,
  harness_eval 68 tests/13 checks all_ok; live up_to_date state and dashboard
  `/api/snapshot` healthy; no network/inference in dashboard.
- **Overhead:** zero inference; minute-tick no-op cheap; actual sync only
  ls-remote + unpushed commit validation + push when ahead.
- **Rollback:** remove git_sync call from `scheduled_tick.cmd`/workflow/dashboard
  additions; clear local state/latch; no history rewrite.


## H-017 - Protected main and corrected sync branch allowlist

- **Correction:** `main` is protected integration; automatic sync NEVER pushes
  main (rejected as `protected_branch` even for compliant commits; policy
  patterns matching main are invalid). Allowlist is `develop`, `harness/*`, and
  exact `explicit_research_branches` entries for `research/*`.
- **Migration:** inspect preflight found `main == origin/main == 30732d74`, no
  unpushed commits, 36 dirty/untracked main-agent files and 0 active jobs; created
  `develop` at the same commit and switched shared worktree preserving all dirty
  work; detached worktrees untouched; no history rewrite/push to main.
- **Verification:** 12 workflow tests (incl. compliant-main rejection and
  explicit research designation), 29 observability tests, context hygiene ok;
  dashboard shows branch role/protected main/auto-push policy.
- **Remaining:** remote commits already on main stay as published history; main
  advances only by reviewed PR + explicit owner approval; owner controls merge.

## H-018 - Scientific support evidence bundle and bounded retrieval

- **Mechanism:** stdlib `scientific_support.py` builds a rebuildable
  `docs/research/support/` cache from authoritative artifacts: 1,466-ID census
  (incl. data directories), provenance/confidence evidence matrix, family
  summaries, linked screen-confirmation transfer pairs, unit-level power
  recalculation, conservative 11-item foundational-contamination triage,
  trajectory/decision-loss indexes, 20 pivotal cards, compact briefing, bounded
  retrieval and file-based handoff queue. Reuses existing `research_evidence.py`
  FTS search/related/ledger/status.
- **Telemetry:** `allowance-audit` reads local OpenCode DB/context telemetry
  read-only; separates measured token/tool/compaction facts, chars/4 estimates,
  aggregate allowance meters and unavailable provider billing internals.
- **Verification:** 9 isolated known-answer/adversarial tests pass; live build
  indexes 1,466 IDs, 27 power rows, 14 transfer pairs, 20 cards; `verify` reports
  0 errors/0 warnings; existing FTS index refreshed (5,237 docs/189 seed rows).
- **Measured sample retrieval:** briefing ~2.2k tokens; M1474 card ~477 tokens
  vs 12,652 B primary docs (~85% smaller at chars/4); M1485 card ~404 tokens vs
  20,806 B (~92% smaller); M1479 card ~325 tokens vs 10,952 B (~88% smaller).
- **Boundaries:** no engine/default/seed edits, no network/LLM calls, no new
  dependencies/daemons, no direct session delivery claim (handoff is
  owner-mediated unless channel explicitly authorized); no Astra-specific
  efficiency benchmark claimed.

## H-019 - Stage-aware research methodology and enforcement reform

- **Authorization:** owner directive 2026-12-27 (scientific exploration and harness reform).
- **Mechanism:** `docs/research/METHODOLOGY.md` defines exploration, mechanism development, confirmation, promotion; `reliability_gate.py check-record` validates lightweight stage records and rejects confirmation/promotion bypass/contamination; `discovery_tools.py validate-proposal --stage` is stage-proportional (strict default confirmation); `foundation_guard.py admission` permits diagnostic exploration/development manifests but blocks production/external evidence; `research_evidence.py` / `scientific_support.py reconsider` expose candidate/cohort-scoped historical closure and material-difference reconsideration; active docs/skills reconciled; transition note provided.
- **Verification:** 11/11 matched before/after behavioral cases; tools 43 tests, discovery 37, foundation 13 pass; context hygiene ok; existing M1474 strict verification record still passes; no engine/seed/default/session changes.
- **Context overhead:** bootstrap always-loaded docs +5.4 KB (~1.4k approx tokens); METHODOLOGY 13.4 KB loaded at boundaries; selective skill/protocol bytes +31 KB only when loaded.
- **Remaining:** deterministic fixture evaluation only; no competitive-strength/allowance claim; historical evidence preserved and strict confirmation/promotion gates retained.

## H-020 - Autonomy-first operating model, support manifest, and deterministic bookkeeping

- **Authorization:** owner autonomy-first transition directive 2026-12-27; between-experiments boundary.
- **Instructions:** rewrote `AGENTS.md`/`CONSTRAINTS.md`/`TASK.md`/`AGENT_CURRENT.md`/`AGENT_LOAD_RULES.md`; condensed `METHODOLOGY.md` and overlapping project skills; marked old handoffs/directives historical. Bootstrap -42.7% (44,658 -> 25,594 B); seven project skills -57.9% (74,004 -> 31,149 B).
- **Support/automation:** `SUPPORT_MANIFEST.md` (25 operations, 15 paths verified); `harness_support.py` brief/capabilities/snapshot/capture/seed-next/seed-reserve/seed-transition; `scientific_support.py capabilities` points to it; `SCI-INTERFACE-01` completed.
- **Enforcement:** context-hygiene tighter active-doc limits (TASK <=10 KB, current <=5 KB, AGENTS <=12 KB, load rules <=5 KB, combined <=14 KB) and required methodology/support references; existing stage-aware record/proposal/admission and strict confirmation/contamination/seed gates preserved.
- **Verification:** autonomy-first eval 8/8; tools 50, discovery 37, foundation 13, context 6, workflow 12 tests pass; manifest verify OK; context check ok=true. Strict confirmation accepted; overlapping validation seeds rejected; real seeds/engine/session untouched.
- **Remaining:** fixture evaluation only (no strength/allowance claim); five support intents are honestly PARTIAL; persistent scheduler/old session not retargeted/terminated; launch awaits owner authorization.

## H-021 - Astra inference-leverage retrieval and coordination support

- **Trace evidence:** snapshot `evaluation/astra_trace_audit_2026-12-27.json`: 100 exec calls, 723,029 output chars, mean 7,230/call, 10 >15k; overlapping orchestration 15 calls/131.6k, source search 37/345.3k, Git 39/325.1k, file reads 62/664.6k, inline Python 46/348.2k, Codex usage 3/44.6k, support requests 8/63.3k.
- **Changes:** `orchestrate.py` incremental `events --after-seq` / `wait --after-seq` with bounded summaries; `code_nav.py` branch/rev-aware lightweight symbol graph (`index/symbol/refs/context/changed`); `harness_support.py changes` Git briefing + changed-symbol map, `artifacts` auto-refreshed metadata search, `agent-usage` compact rollout usage; `research_evidence.py` source-signature auto-refresh; `scientific_support.py request-next --claim`; manifest/README exposure.
- **Verification:** 132 tests pass (tools 64, discovery 37, foundation 13, context 6, workflow 12); `harness_eval all_ok=true`; autonomy eval 8/8; manifest 32 operations/17 paths; support verify 0/0; context hygiene ok. Indexes: code_nav 193 files/2,772 symbols; artifacts 18,454 files; FTS 5,245 docs/189 seed rows.
- **Preserved:** original source lines/diffs/evidence links remain available; no engine/default/seed/session/restricted-asset changes; no network/deps/subagents. Heuristic Rust scanner and metadata-only artifact cache limitations documented.
