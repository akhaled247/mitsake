# Mitsake support capability manifest

**Purpose:** one discoverable map from developer intent to an existing local,
deterministic capability. No network, LLM calls, paid services, plugins, or new
dependencies. The CLI is `docs/research/tools/harness_support.py`; run commands
from the repository root with `mitsake/.venv/Scripts/python.exe`.

**Status:** `READY` = validated invocation and test; `PARTIAL` = useful existing
component, but the generic intent still needs a small developer-supplied setup;
`PLANNED` = not implemented and not a promise.

**Operation contract:** commands are local deterministic Python (stdlib unless an
already-installed optional library is named); no network/LLM calls; output is
concise text or `--json` with source paths; `--help` lists required/optional
parameters and default bounds. Exit `0` = success, nonzero = rejected/error.
Generated support data records provenance/freshness in `data/build_meta.json`
and `verification_report.json`; source artifacts remain authoritative. Run
`harness_support.py verify` after manifest edits and the relevant test/verify
command shown below. `PARTIAL` rows state their missing generic adapter.

| Intent | Status | Invoke | Output | Limits / verification |
| --- | --- | --- | --- | --- |
| Orient quickly | READY | `python docs/research/tools/harness_support.py brief` | Compact git, next seed, jobs, latest experiments, open requests | Read-only; no full log or checkpoint dump |
| Discover support | READY | `python docs/research/tools/harness_support.py capabilities --query <word>` | Ranking-free filtered operation table | Reads this manifest; `verify` checks referenced paths |
| Capture provenance | READY | `python docs/research/tools/harness_support.py snapshot --artifact <path> --out <json>` | Git revision/dirty state, environment, artifact SHA-256/bytes | Read-only except optional output; no secrets captured |
| Save lightweight evidence | READY | `python docs/research/tools/harness_support.py capture --stage exploration --id <ID> --question <q> --investigation <what> --observations <obs> --uncertainty <unc> --artifact <path> --next-step <next>` | Validated exploration/development JSON with automatic revision/environment/artifact provenance | Uses existing `reliability_gate.py`; refuses bypass/confirmation fields; optional, not required for every activity |
| Reserve official seeds | READY | `python docs/research/tools/harness_support.py seed-reserve --experiment <M####> --count <n> --description <text>` | Appends one `RESERVED_NOT_INVOKED` ledger row at the next free range | Official blocks require an `M####` experiment; rejects overlap; never reuse retired/consumed seeds |
| Advance seed lifecycle | READY | `python docs/research/tools/harness_support.py seed-transition --experiment <M####> --start <seed> --to INVOKED_RETIRED` or `--to CONSUMED --evidence <summary-path>` | Atomic status update with before/after JSON | Only `RESERVED_NOT_INVOKED -> INVOKED_RETIRED -> CONSUMED`; `CONSUMED` requires an existing non-empty evidence artifact; no rollback |
| Check next seed | READY | `python docs/research/tools/harness_support.py seed-next` | Next unused numeric seed | Conservative scan of the existing ledger; read-only |
| Retrieve history | READY | `python docs/research/tools/scientific_support.py briefing` or `card <ID>` or `reconsider <ID>` | Bounded briefing/card/reconsideration with provenance | Rebuildable derived cache; originals remain authoritative; candidate/cohort closure is not mechanism exhaustion |
| Search evidence/ledger | READY | `python docs/research/tools/research_evidence.py search <text>` or `related <ID>` or `closed <text>` or `ledger --seed <n>` | Compact hits, evidence card, ledger rows, active-job advisory | Local SQLite FTS cache; queries auto-refresh when indexed sources change (explicit `build` remains available); read-only source evidence |
| Inspect public positions | READY | `python docs/research/tools/position_lab.py list --category <cat> --limit 20` | Normalized public-only positions or validation/stats | Hidden-information fields rejected; 59 seeded records; validation split currently empty |
| Exact math/support calculations | READY | `python docs/research/discovery/tools/discovery_tools.py bayes --file <json>` or `ev` or `evsi` | Exact/known-answer JSON calculation | Stdlib only; math claim still needs assumptions/provenance; validation tests exist |
| Validate a proposal | READY | `python docs/research/discovery/tools/discovery_tools.py validate-proposal --file <json> --stage exploration` | Stage-proportional errors/warnings | Strict confirmation default; exploration/development lightweight |
| Validate an evidence record | READY | `python docs/research/reliability/reliability_gate.py check-record <json>` | `ok`, errors, warnings, stage | Lightweight stages reject confirmation/statistical/seed bypass; legacy strict checks preserved |
| Check foundation admission | READY | `python docs/research/foundation/foundation_guard.py admission --manifest <json> --json` | Structured checks and errors | Active restrictions always enforced; exploration/development cannot admit production/external ranks |
| Independent subsystem checks | READY | `python docs/research/foundation/foundation_checks.py run --write-records` | Tiny live/reference checks and dependency-keyed records | Read-only engine probes on tiny fixtures; not a full test suite or strength claim |
| Verify reproducibility | READY | `python docs/research/harness/evaluation/harness_eval.py --out docs/research/harness/evaluation/latest_results.json` | Test counts, retrieval checks, position safety, context hygiene | Inherited tests only; no new claims about competitive strength |
| Orchestrate DeepSeek developer | READY | `python docs/research/tools/orchestrate.py send --thread <T> --text "<directive>"` / `reply --message-id <MSG-ID> --status completed --summary "<result>"` | Durable Astra→DeepSeek thread in `docs/research/orchestration/messages.jsonl`; delivers directives through the local OpenCode API and records replies | Localhost only; no policy override; `steer` default (delivered before next model call), `queue` opt-in; see `docs/research/orchestration/README.md` and isolated tests |
| Poll orchestration incrementally | READY | `python docs/research/tools/orchestrate.py events --role orchestrator --after-seq <n> --limit 20` / `wait --thread <T> --after-seq <n> --timeout 900` | Only events after the log cursor with `next_seq`; no full-log rereading | Monotonic cursor from `seq`; local file wait; no event daemon; use JSON only when needed |
| Brief a claimed node | READY | `python docs/research/tools/experiment_brief.py --node <ID>` (wrapper for `experiment_lifecycle.py brief`) | Compact node hypothesis/gate/prior-evidence/artifact pointers and protocol reminder | Reads tree only; no full-tree/log dump; see `docs/research/harness/EXPERIMENT_LIFECYCLE_PROTOCOL.md` |
| Prepare node run | READY | `python docs/research/tools/prepare_node.py --node <ID> --plan <plan.json> --json` | Fresh local nonofficial seed block, prereg skeleton, frozen file hashes, ignored run workspace | Refuses existing workspace/seed overlaps; never allocates official seeds; stdlib only |
| Run experiment stages | READY | `python docs/research/tools/run_experiment.py --node <ID> --tier <0\|1\|2\|all> --background --json` (also `status`/`wait`) | Compact launch/status/completion JSON; raw logs remain on disk | Background worker, per-stage timeout, `--resume`; no model polling; local processes only |
| Complete node verdict | READY | `python docs/research/tools/complete_node.py --node <ID> --verdict <verdict.json> --reply-to <MSG-ID> --json` | Tree update, canonical result JSON, auto-rendered closeout/handoff, explicit-path Conventional Commit, optional reply | Refuses non-running node (unless `--force`), staged pre-existing files, Tier 1 success claims; `--dry-run`/`--no-commit` supported |
| Batch run planned nodes | READY | `python docs/research/tools/run_queue.py --queue <queue.json> --json` | Sequential prepared/batch plan execution and completion summary | Stops on promotion/inconclusive/blocked/missing verdict/error; local only |
| One-call targeted checks | READY | `python docs/research/tools/harness_check.py --py <path> --js <path> --pytest <test> --policy-message "..." --json` | Compact pass/fail summary with bounded failure tail | No full logs; nonzero on any failed check |
| Audit token usage | READY | `python docs/research/tools/token_ledger.py --session <ses_id> --by phase` or `--by node` / `--by turn` | Read-only token/cache/turn/compaction ledger per session/day/phase/node/turn | Local OpenCode SQLite read-only; phase/node attribution is heuristic |
| Read source symbols/graph | READY | `python docs/research/tools/code_nav.py symbol <name>` / `refs <name>` / `context <name>` / `changed --base <rev>` | Definitions, bounded references, raw context snippets, changed-symbol map; supports `--rev` via git grep/show | Navigation aid: Python AST + best-effort Rust declaration scanner, not a type checker/LSP replacement; inspect path:line originals for consequential work; cache under `docs/research/tools/index/` is ignored/rebuildable |
| Get Git change briefing | READY | `python docs/research/tools/harness_support.py changes --limit 10` or `changes --base <rev> --symbols --json` | Compact branch/status, recent commits, diff stat, changed/untracked paths, optional changed symbols | Bounded lists; raw git still available for full diffs; no stage/commit action |
| Find research artifacts | READY | `python docs/research/tools/harness_support.py artifacts --query <regex> --limit 20` | Newest matching artifact paths/IDs/mtime/size from auto-refreshed metadata cache | Metadata only (md/json/jsonl/py under named roots); for content use research_evidence search/card; cache auto-updates on scan |
| Check Astra/Codex usage | READY | `python docs/research/tools/harness_support.py agent-usage` | Compact last token usage, thread total, context window, rate-limit windows | Reads latest local Codex rollout tail only; no provider billing claim; explicit `--rollout` supported |
| Claim next support request | READY | `python docs/research/tools/scientific_support.py request-next --priority high --claim` | Full next pending request; `--claim` marks it running | Selection is deterministic priority/age, not semantic assignment; update via `request-update` when finished |
| Create support request | READY | `python docs/research/tools/scientific_support.py request-create --request-id <ID> --question <q> --operation <op> --scope <scope> --acceptance <criteria> --priority normal` | Idempotent file request under `docs/research/support/handoff/requests/` | Owner-mediated unless a channel is explicitly authorized; do not claim delivery |
| Update support request | READY | `python docs/research/tools/scientific_support.py request-update <ID> --status completed --result <summary> --uncertainty <u> --verification <v> --artifact <path>` | Updated request with concise response envelope | One response per request; keep large evidence in artifacts |
| Measure local context/allowance | READY | `python docs/research/tools/scientific_support.py allowance-audit --write` or `python docs/research/context_dashboard.py` | Local token/tool/cache/allowance observations | Read-only local telemetry; provider billing internals are unavailable and not invented |
| Evaluate candidate vs champion | PARTIAL | Start from `mitsake/scripts/ex043_macondo_panel.py` plus a frozen panel adapter, supervised by `mitsake/scripts/research_panel_runner.py`; inspect `mitsake/scripts/m1473_panel_tools.py` or `mitsake/scripts/m1474_panel_tools.py` for the current pattern | Paired game artifacts/audits when a route is frozen | No generic one-click candidate orchestrator exists; developer supplies/freeze candidate kwargs, controls, clock, and route. Confirmation requires fresh seeds and prospective criteria |
| Measure search/compute cost | PARTIAL | Use `search-diagnostics` and `rust-performance` skills with existing profiling/test scripts | Wall/CPU/throughput measurements on named fixtures | No single cross-hardware benchmark runner; keep timing-sensitive work isolated; diagnostics are not strength |
| Estimate recoverable value | PARTIAL | Use `scientific_support.py power`, `contamination`, `decisions`, `card` plus a small diagnostic script | Evidence cards, power/contamination triage, decision-loss index | No generic causal estimator; developer supplies the counterfactual/oracle design; privileged diagnostics must be explicitly isolated |
| Independent review | PARTIAL | Use `deepseek-research-reliability` + `systematic-debugging` with a bounded review packet | Findings with reproduction/severity | Subagents remain disabled; use an authorized fresh-context session/owner channel only when available; no paid model fallback |
| Publication preparation | PARTIAL | Use `scientific_support.py briefing`, `family`, `card`, `artifact` plus `paper-lookup` / `literature-review` | Bounded evidence bundle and literature pointers | No automatic publication pipeline and no mandate to write papers; preserve originals |
| Verify this manifest | READY | `python docs/research/tools/harness_support.py verify` | JSON/Markdown check of manifest rows and referenced paths | Structural/path check only; status claims are backed by existing tests and commands |

## Boundaries

- Support tools never edit engine defaults, promote champions, contact NASPA, or
  transfer restricted assets. Official seed mutation is limited to the two
  explicit lifecycle commands above; `seed-reserve` cannot create exploratory or
  privileged seed claims.
- Derived summaries/cards/briefing never override original artifacts. Confirm
  scientific claims with `docs/research/METHODOLOGY.md` and the stage-aware
  validation/admission tools.
- The manifest is intentionally narrower than the repository: add a row only
  after a capability is actually validated and useful.
