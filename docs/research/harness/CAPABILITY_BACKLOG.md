# Harness capability audit and prioritized backlog

Snapshot: 2026-12-26 ~22:55–23:00 UTC. Evidence is from the local repository,
running dashboard/supervisor state, and a read-only aggregate over the main
session's OpenCode `session_part` tool records. No engine source, active job, or
formal experiment state was changed.

## 1. Current capability inventory (verified)

| Area | Existing capability | Status / evidence |
| --- | --- | --- |
| Research protocol | `scrabble-autonomous-research`, reliability, context, persistence, discovery skills; 44 project/repo skills total (19 `.opencode`, 25 `.agents`) | Discoverable; overlap audit in `docs/research/discovery/CAPABILITY_AUDIT.md`; no skill removed |
| Observability | `observability/server.py` localhost dashboard (read-only), collectors/tests | Running healthy (`/api/health` ok); separate from main agent; does not fix repeated CLI reads |
| Persistence | `persistence/supervisor.py`, Windows scheduled task documented, `OPERATIONS_SUMMARY.md` | Supervisor/state active; one running M1472 job observed; no duplicate prompt/job observed |
| Reliability | `reliability_gate.py`, `mutation_probe.py`, `score_reliability_benchmark.py`, matrices/records | Existing 8 M14xx verification records/matrices; tests/benchmark available |
| Discovery/math | `discovery_tools.py` (exact Bayes/EV/CVaR/EVSI, proposal validation, triggers, transfer search), `interdisciplinary-algorithm-discovery` skill | 15 tests pass; retained; enhanced E2 judge 12/12 vs 11/12 baseline in single sample, higher token overhead (see discovery evaluation report) |
| Research artifacts | 1,646 `mitsake/scripts/*.py`; 10,281 vault experiment files; 3,400 markdown files (10.56 MB); 181 seed-ledger rows | Rich but heterogeneous; main-agent retrieval cost is high |
| Experiment tooling | Per-experiment `m{N}_panel_tools.py` copies (26 files, 0.39 MB), `ex043_macondo_panel.py`, `research_panel_runner.py`, freeze/audit/analysis scripts | Functional and heavily used; each experiment copies/tweaks a ~421-line script; preserved frozen scripts must not be rewritten casually |
| Position/racing | Frozen public position files (`M-690`, `M-1056/57/58`, `M1100/1101`, etc.), collectors/oracles, paired racing (`M-386`), successive halving (`m724_*`, `m749_*`), allocator scripts | Many existing experiments; do **not** add duplicate racing framework without fresh evidence |
| Local compute | AMD Ryzen 7 PRO 8840HS (8 cores/16 logical), 28 GB RAM, Radeon 780M (telemetry not configured); SymPy 1.14, NumPy 2.5.5, NetworkX 3.7, pytest 9.1.1, torch CPU | Active panel uses 4 workers; harness work must avoid timing-sensitive contention. SciPy/Z3/OR-Tools/Hypothesis absent |

## 2. Evidence-supported bottlenecks

### A. Repeated operational reading/polling consumes assistant turns and context
Read-only aggregate over the main session `ses_d4ffcf811ffexxDHtXQbn6hjwu`
(1,416 tool parts):

- 1,090 shell calls, 200 edits, 76 writes, 32 direct reads; 4,483,024 characters
  of tool output (up to 57k chars in one result).
- 351 shell commands read text (`Get-Content`), 151 listed files/dirs, 95
  PowerShell heredocs, 104 inline `python -c` analyses, 68 `Start-Sleep` poll
  commands.
- 79 commands referenced `benchmark-seeds.md` (647 KB / 1,472 lines); 126
  referenced `RESEARCH_LOG.md`/`SESSION_CHECKPOINT.md` (vault research log 156 KB;
  checkpoint read directly 24 times); 150 invoked per-experiment `panel_tools.py`.
- Top invoked scripts: `ex043_macondo_panel.py` (90), `m1465_panel_tools.py` (25),
  `m1460_panel_tools.py` (23), `m1417_panel_tools.py` (22); 54 distinct scripts
  invoked; 6 failed tool calls.
- The session's cumulative counters are ~2.82M input + 472M cached-read tokens
  (processed counters; cost 0.0 under fixed subscription), illustrating the
  importance of compact retrieval and stable prefixes.

### B. Research memory is large but lacks a compact retrieval interface
- `benchmark-seeds.md` 647,616 B, vault `RESEARCH_LOG.md` 156,413 B,
  `AGENT_CURRENT.md` 122,997 B, `RESEARCH_INDEX.md` 112,675 B, 3,400 vault
  Markdown files (10.56 MB), 1,646 scripts.
- Existing `discovery_tools.py` covers transfer/stagnation but not evidence
  lookup, seed-ledger lookup, or compact per-experiment cards.
- Result: repeated full-file reads and ad hoc inline Python parsing; hard to find
  related experiments, closed directions, exact seed disposition, or artifacts
  without reading large files.

### C. Public position assets are fragmented and inconsistent
- Existing frozen files use multiple schemas: M-690 rows (`rows`), M-1056/57/58
  `positions` with `public_view`, M1100/1101 `positions` with `position_id`,
  split/stratum fields. Some files include recorded actions/roots that should
  not enter a public lab by default.
- No single deterministic manifest gives split separation, category tags,
  public-field validation, hidden-information rejection, or a compact list/show
  interface. (Existing M1102/etc. files were not auto-imported because their
  safety/format was not verified in this pass.)

### D. Existing racing/multifidelity and counterexample work is not missing — it is dispersed
- Existing scripts/experiments already cover steady-state racing, successive
  halving, allocator diagnostics, adversarial positions, oracles, postmortems,
  and mutation probes. Adding another generic racing/fuzzing framework would
  duplicate and risk changing frozen comparability.
- The higher-value gap is retrieval/registration/cataloguing and consolidating
  repeated experiment plumbing after evidence.

### E. Timing-sensitive computation needs explicit harness deference
- M1472 (Pareto candidate pool screen) was running during this audit (control
  40/40, candidate progressing, zero errors) with 4 search workers and 2,000 ms
  actor clock/audit ceiling. During audit, one overly broad JSON scan was
  stopped immediately to avoid contention.
- A lightweight status tool now reports active arms and emits a timing-sensitive
  advisory; no new daemon/agent was introduced.

## 3. Prioritized improvement backlog

Scores are qualitative estimates, not validated probabilities.

| Priority | ID | Improvement | Expected impact | Cost / risk | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| P0 | H-003 | Deterministic evidence/ledger/status CLI (`research_evidence.py`) with local FTS5 index, compact related cards, closed-route lookup, seed ledger queries | High: cuts repeated full-file reads/polls, makes prior evidence/seed status fast and attributable | Low–medium; stdlib/SQLite; index regenerable; read-only queries | 351 Get-Content, 79 seed-ledger refs, 68 sleeps, 4.48M output chars | **Implemented + tested**; see `HARNESS_EVIDENCE.md` |
| P0 | H-004 | Persistent public position lab (`position_lab.py`) with normalized splits/categories, hidden-info allowlist validation, deduplicated corpus | High for diagnostic reuse and safe corpus growth | Low; imports only verified public files; 59 records seeded | 6 heterogeneous public position files; no unified safe catalog | **Implemented + tested**; validation split supported, currently empty |
| P1 | H-005 | Generic panel experiment toolkit/template replacing 26 copy-pasted `panel_tools` files | High maintenance/error reduction; potentially cuts long command setup | Medium–high; frozen per-experiment scripts must stay immutable; needs compatibility layer and careful audit | 26 copies (0.39 MB), 150 panel_tools calls, repeated string-replacement creation of `m1472_panel_tools.py` | Backlog; needs design preserving frozen scripts |
| P1 | H-006 | Counterexample miner: deterministic import of historical losses/engine disagreement/known bug witnesses into position lab with split/leakage checks | Medium–high: prevents regressions and targets real failures | Medium; reuse existing oracles/audit outputs; avoid duplicating `m619`/`m735` etc. | Position lab currently has only existing frozen sets; existing counterexample scripts isolated | Backlog |
| P1 | H-007 | Compact opponent behavioral fingerprint tool over existing panel turns (disagreement, clock use, endgame, leave/defense, candidate diversity) | Medium: informs targeted opponent/general weaknesses | Medium; existing scripts may partially cover; requires independent validation and no opponent-oracle assumption | Existing `m599_cross_opponent_analysis.py`, `m1431`, `m1432`, etc.; no single reusable compact CLI verified | Backlog |
| P1 | H-008 | Event-driven job progress notification/wait helper to replace repeated sleep polls | Medium if main agent adopts it | Low–medium; must not duplicate supervisor or hang shell calls | 68 Start-Sleep commands; current background job pattern | Backlog; observe whether status CLI reduces polling first |
| P2 | H-009 | Multi-fidelity screening calibration audit (existing racing/sequential scripts vs actual strength) | Medium; could reduce expensive screens | Medium; many existing experiments/scripts; risk of duplicate route | `M-386`, `M-674`, `m724_*`, `m749_*`, etc. already exist | Backlog / evidence synthesis, not new implementation |
| P2 | H-010 | Optional solvers/libraries (SciPy/Z3/OR-Tools/Hypothesis/PyMC/JAX) | Unknown; only if concrete mathematical/constraint problem justifies | Requires authorization; environment/dependency cost | Existing SymPy/NumPy/NetworkX unused in many scripts; prior tooling audit noted absent | Not authorized / not installed |
| P2 | H-011 | Periodic skill consolidation/evaluation cleanup | Low–medium; reduces prompt/complexity drift | Low; but deletion/reduction needs evidence of non-use | 44 skills, overlapping scientific/literature/context workflows | Not changed this pass; audit recorded |

## 4. Changes to existing skills / removals

- **No existing skill removed, rewritten, or consolidated** in this pass. Earlier
  discovery skill remains installed and unchanged (a small directive update will
  point to the new tools only if useful).
- **No duplicate racing framework, new daemon, plugin, OS task, or dependency
  installed.**
- Existing dashboard, supervisor, reliability, and discovery utilities were
  retained unchanged.

## 5. Remaining limitations

- Live evidence/position tools cover **existing authoritative artifacts**; they
  do not automatically mine arbitrary new files unless a source is verified or
  added through the validated `add` command.
- Position lab validation split is supported but currently has **0 validation
  records** (43 exploratory, 16 held-out from verified sources). Do not relabel
  exploratory positions as validation.
- Evidence index stores generated SQLite under
  `docs/research/tools/index/`; it must be refreshed after new experiments or
  artifacts (`build`/`--refresh`). Parsing malformed JSONL records preserves
  issues rather than fixing source records.
- No downstream playing-strength gain is claimed from harness tools; research
  outcomes still require valid engine experiments and gates.
- `research_evidence.py status` reports recent progress files and active job
  state; it is an advisory, not a scheduler or permission gate.

## 6. Next recommended improvements

1. Observe whether the main agent uses the evidence/ledger/status CLI; measure
   repeated-command reduction before adding a blocking wait helper.
2. Design H-005 as a non-invasive shared panel utility/template preserving every
   frozen per-experiment script; evaluate on a future non-critical experiment.
3. Build H-006 counterexample mining on top of the validated position lab and
   existing independent oracles, with strict split separation and provenance.
4. Only after concrete mathematical need, request authorization for a specific
   solver dependency rather than installing a suite.
