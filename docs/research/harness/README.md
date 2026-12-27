# Single-agent research harness tools

Shared deterministic tooling maintained by the parallel harness engineering
thread; the main research agent owns research/engine decisions. Nothing here
changes engine source, seed policy, formal acceptance gates, or the main model.

## Quick commands

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'

# 1) Autonomy-first support entry point (manifest, brief, provenance, capture, seed lifecycle)
& $py docs\research\tools\harness_support.py capabilities --query seed
& $py docs\research\tools\harness_support.py brief
& $py docs\research\tools\harness_support.py verify
& $py docs\research\tools\harness_support.py snapshot --artifact <path>
& $py docs\research\tools\harness_support.py capture --stage exploration --id EXPL-XXXX --question <q> --investigation <what> --observations <obs> --uncertainty <unc> --artifact <path>
& $py docs\research\tools\harness_support.py seed-next
& $py docs\research\tools\harness_support.py seed-reserve --experiment M#### --count <n> --description "<text>"
& $py docs\research\tools\harness_support.py seed-transition --experiment M#### --start <seed> --to INVOKED_RETIRED
& $py docs\research\tools\harness_support.py changes --limit 10
& $py docs\research\tools\harness_support.py changes --base <rev> --symbols --json
& $py docs\research\tools\harness_support.py artifacts --query anytime --limit 20
& $py docs\research\tools\harness_support.py agent-usage
& $py docs\research\tools\code_nav.py symbol <name>
& $py docs\research\tools\code_nav.py context <name> --limit 2 --refs 5
& $py docs\research\tools\code_nav.py changed --base HEAD --symbols
& $py docs\research\tools\orchestrate.py events --role orchestrator --after-seq 0

# 2) Evidence / seed-ledger / compact status (local SQLite FTS5; read-only queries)
& $py docs\research\tools\research_evidence.py status
& $py docs\research\tools\research_evidence.py related M1468
& $py docs\research\tools\research_evidence.py closed "depth-2"
& $py docs\research\tools\research_evidence.py search "paired sampling" --limit 6
& $py docs\research\tools\research_evidence.py ledger --experiment M1472
& $py docs\research\tools\research_evidence.py ledger --seed 20304312
& $py docs\research\tools\research_evidence.py build        # refresh after new records

# 1b) Scientific support evidence bundle / compact briefing / bounded retrieval
& $py docs\research\tools\scientific_support.py briefing
& $py docs\research\tools\scientific_support.py card M1474
& $py docs\research\tools\scientific_support.py transfer --id M1474
& $py docs\research\tools\scientific_support.py power --id M1474
& $py docs\research\tools\scientific_support.py contamination --id M1461
& $py docs\research\tools\scientific_support.py allowance-audit --write
& $py docs\research\tools\scientific_support.py build && & $py docs\research\tools\scientific_support.py verify

# 2b) Stage-aware harness behavioral evaluation + methodology
& $py docs\research\harness\evaluation\stage_aware_eval.py --out docs\research\harness\evaluation\stage_aware_reform_results.json
& $py docs\research\foundation\foundation_guard.py admission --manifest <stage-record-manifest.json> --json

# 2) Public position laboratory (hidden-information-safe public_view only)
& $py docs\research\tools\position_lab.py sync
& $py docs\research\tools\position_lab.py list --category endgame --limit 20
& $py docs\research\tools\position_lab.py show M1056-...
& $py docs\research\tools\position_lab.py validate
& $py docs\research\tools\position_lab.py stats

# 3) Deterministic harness evaluation (tests + live known-answer checks)
& $py docs\research\harness\evaluation\harness_eval.py --out docs\research\harness\evaluation\latest_results.json
```

## Files

| Path | Purpose |
| --- | --- |
| `docs/research/SUPPORT_MANIFEST.md` | Concise developer-intent → validated support capability manifest |
| `docs/research/AUTONOMY_FIRST_TRANSITION_REPORT.md` | Transition outcomes, footgun audit, verification, launch procedure |
| `docs/research/harness/evaluation/autonomy_first_eval.py` | Deterministic workflow + instruction-surface evaluation |
| `docs/research/harness/evaluation/AUTONOMY_FIRST_EVALUATION.md` | Evaluation report |
| `docs/research/tools/harness_support.py` | Brief, capabilities, provenance snapshot, lightweight capture, and deterministic seed lifecycle |
| `docs/research/tools/code_nav.py` | Branch/rev-aware lightweight symbol index, refs, bounded source context, changed-symbol map |
| `docs/research/tools/orchestrate.py` | Astra?DeepSeek bridge with durable log, incremental `events`, `wait`, and replies |
| `docs/research/harness/ASTRA_INFERENCE_LEVERAGE_AUDIT_2026-12-27.md` | Trace-based overhead audit, implementation, and limits |
| `docs/research/harness/evaluation/astra_trace_audit_2026-12-27.json` | Aggregate trace snapshot used for the audit |
| `docs/research/METHODOLOGY.md` | Authoritative four-stage methodology and anti-bypass contract |
| `docs/research/STAGE_AWARE_TRANSITION_2026-12-27.md` | Concise transition instructions for Astra/DeepSeek |
| `docs/research/harness/evaluation/stage_aware_eval.py` | Deterministic before/after stage-aware behavior + context-overhead evaluation |
| `docs/research/harness/evaluation/STAGE_AWARE_REFORM_EVALUATION.md` | Measured behavioral/overhead evaluation report |
| `docs/research/harness/evaluation/stage_aware_reform_results.json` | Generated stage-aware evaluation results |
| `docs/research/tools/research_evidence.py` | FTS5 index/search/related/closed/ledger/status CLI |
| `docs/research/tools/scientific_support.py` | Rebuildable census/matrix/family/transfer/power/contamination/card briefing and bounded retrieval CLI |
| `docs/research/support/` | Generated support evidence bundle, allowance audit, evaluation, and file-based handoff protocol |
| `docs/research/tools/tests/test_research_evidence.py` | 12 isolated tests |
| `docs/research/tools/index/research_index.sqlite` | Generated cache (rebuildable, ~30 MB; not authority) |
| `docs/research/tools/position_lab.py` | Public position corpus sync/add/list/show/validate/stats |
| `docs/research/tools/tests/test_position_lab.py` | 5 isolated tests (hidden-field/split safety) |
| `docs/research/tools/humanities_reasoning.py` | Deterministic ACH / case-precedent / argument-reconstruction validation |
| `docs/research/tools/tests/test_humanities_reasoning.py` | 5 isolated tests |
| `docs/research/humanities/` | Evidence review, concrete applications, and validated examples for expert/humanities reasoning |
| `docs/research/position_lab/positions.jsonl` | Normalized public-only corpus (59 seeded records) |
| `docs/research/position_lab/manifest.json` | Counts/source report/rejections/manifest |
| `docs/research/harness/CAPABILITY_BACKLOG.md` | Audit, bottleneck evidence, prioritized backlog |
| `docs/research/harness/HARNESS_EVIDENCE.md` | Human-readable intervention evidence/overhead/rollback |
| `docs/research/harness/interventions.jsonl` | Append-only intervention records |
| `docs/research/harness/evaluation/harness_eval.py` | Deterministic eval suite for new capabilities |
| `docs/research/harness/evaluation/latest_results.json` | Latest evaluation output |
| `docs/research/foundation/` | Foundation integrity layer: identities, contracts, independent checks, admission, health/ROI/scan/capability index |
| `docs/research/workflow/VERSION_CONTROL_POLICY.md` | Conventional Commits, authorship and staged-content policy (tracked hooks) |
| `docs/research/context_hygiene/` | Instruction authority/hygiene checks, contamination register, archive restore, untrusted-content scan |

## Design rules

- Read-only queries never edit authoritative research records; the seed ledger
  is parsed, never mutated by `research_evidence.py`.
- The evidence index is a cache built from existing artifacts; it does not
  replace canonical vault logs/closeouts/`EXPERIMENTS.jsonl`.
- Position lab imports only verified public sources, allowlists public fields,
  rejects hidden-information keys, preserves provenance, and keeps split labels
  without relabeling exploratory data as validation/heldout.
- No inference calls, external services, new dependencies, daemons, or main
  prompt changes are introduced by these tools.
- During an active timing-sensitive panel (`research_evidence.py status` shows
  `timing_sensitive_active=True`), avoid CPU-heavy harness work; index rebuild
  is explicit and measured at ~8 s on one idle-priority core.

## Rollback

Each tool is self-contained and additive:

- H-003: remove `docs/research/tools/research_evidence.py`, its test, and
  `docs/research/tools/index/`.
- H-004: remove `docs/research/tools/position_lab.py`, its test, and
  `docs/research/position_lab/`.
- Earlier H-001/H-002 rollback details are in `HARNESS_EVIDENCE.md`.

`interventions.jsonl` is append-only; add a new status/rollback record rather
than rewriting past evidence.
