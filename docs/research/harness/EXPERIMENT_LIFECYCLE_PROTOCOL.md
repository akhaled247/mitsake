# Deterministic experiment lifecycle protocol

**Purpose:** keep deterministic work in scripts so an agent session only does
novel mechanism design, non-trivial implementation, and judgment calls. One
command per phase; compact outputs; no hand-written boilerplate and no polling
loops in the model.

Tools live in `docs/research/tools/`; use `mitsake/.venv/Scripts/python.exe`.
Run from the repository root. All tools are local, stdlib-only, and do not
change engine defaults or call external services.

## Fresh-session workflow (per node)

1. **Claim** the exclusive next tree node:
   ```powershell
   $py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
   & $py docs\research\tools\experiment_tree.py next --claim --json
   ```
   If a node is already `running`, resume that node; if `exhausted`, report and
   stop instead of inventing work. Keep exactly one node active.
2. **Brief** the clean session (compact node + evidence pointers, not the full tree):
   ```powershell
   & $py docs\research\tools\experiment_brief.py --node A133
   & $py docs\research\tools\experiment_brief.py --node A133 --json
   & $py docs\research\tools\experiment_brief.py --node A133 --prompt
   ```
   Start a fresh session for the node (or after compaction/context growth) from
   this brief (use `--prompt` for a ready launch prompt) + the node's relevant
   source files; do not carry a multi-hundred-thousand-token rolling context
   across nodes.
3. **Prepare** a run plan (prereg skeleton, fresh local seed block, frozen hashes):
   ```powershell
   & $py docs\research\tools\prepare_node.py --node A133 --plan plan.json --json
   ```
   Run state lives under ignored `docs/research/tools/index/lifecycle/<NODE>/`;
   the preparer writes `plan.json`, `manifest.json`, `prereg.md`, and hashes
   listed plan files plus git revision. Fill any missing scientific/gate details
   in the prereg BEFORE running; never alter criteria after outcomes.
4. **Run** stages/panels in the background through the script:
   ```powershell
   & $py docs\research\tools\run_experiment.py --node A133 --tier 1 --background --json
   & $py docs\research\tools\run_experiment.py --node A133 status --json
   & $py docs\research\tools\run_experiment.py --node A133 wait --timeout 3600 --json
   ```
   `run` returns a <1 KB launch payload (run_id, state/log/completion paths).
   Never sit in a sleep/Get-Content poll loop; wait outside the model or resume
   when completion is observed. Stage output goes to log files; only compact
   exit/status JSON returns to the model. `--resume` skips completed stages.
5. **Complete** from one verdict JSON (one command does tree/bookkeeping/docs/commit/reply):
   ```powershell
   & $py docs\research\tools\complete_node.py --node A133 --verdict verdict.json `
       --reply-to MSG-YYYY... --json
   ```
   This validates the verdict, updates `experiment_tree.json` (`status`, `tier`,
   `summary`, `artifacts`), writes canonical
   `docs/research/discovery/<NODE>_RESULT_<date>.json` and auto-rendered
   `<NODE>_CLOSEOUT_<date>.md`, updates ignored `handoff.json`, stages only the
   explicit node paths, commits with a generated Conventional Commit, and
   optionally replies on the orchestration thread. Default is commit;
   use `--dry-run` to preview or `--no-commit` when a parent workflow owns the
   commit. It refuses to run on non-`running` nodes without `--force` and
   refuses to commit when unrelated files are already staged.
6. **Continue** to the next claimed node or stop on tree exhaustion.

## Batch Tier 0/1 screening

`run_queue.py` runs a list of prepared/plan JSON nodes sequentially and stops on
the first promotion (`running`), `inconclusive`/`blocked`, missing verdict, or
error. It is itself launched in the background when long:

```powershell
& $py docs\research\tools\run_queue.py --queue queue.json --no-commit --json
```

`queue.json`:
```json
{
  "schema": "mitsake-node-queue/v1",
  "items": [
    {"plan": "docs/research/discovery/tools/A134_plan.json", "tier": 1,
     "message_id": "MSG-...", "claim": true}
  ]
}
```
Each plan's last stage should write the verdict JSON (`verdict_file` in the
plan item or stage, default `<run_dir>/verdict.json`) so completion is automatic.
Use `--dir plans/` to scan a directory of generated plan JSON files. Queue
claims proposed nodes when `claim` is true (default true). Use `--dry-run` to
inspect without running.

## Plan JSON (`mitsake-node-plan/v1`)

```json
{
  "schema": "mitsake-node-plan/v1",
  "node": "A133",
  "title": "Edge migration",
  "hypothesis": "short restatement or omitted (brief has full text)",
  "gate": "predeclared gates/decision rule (or use gates list)",
  "candidate": "opt-in flag/selector",
  "control": "champion/frozen control",
  "seed_count": 1000,
  "seed_base": null,
  "files": ["docs/research/discovery/tools/a133_tier01.py", "mitsake/scrabble_engine/agents.py"],
  "gates": ["Tier 0 activation >= 1%", "Tier 1 promote if ...", "Tier 2 ..."],
  "verdict_file": "docs/research/tools/index/lifecycle/A133/verdict.json",
  "stages": [
    {
      "name": "tier0_tier1",
      "tier": 1,
      "argv": ["{root}/mitsake/.venv/Scripts/python.exe",
               "docs/research/discovery/tools/a134_tier01.py"],
      "cwd": ".",
      "timeout_seconds": 3600,
      "env": {"SCRABBLE_ENGINE": "rust"}
    }
  ]
}
```
- `argv` is a list (preferred; no shell quoting) or a string command. Placeholders
  `{root}`, `{node}`, `{run_dir}`, `{run_id}`, `{seed_base}`, `{seed_end}`,
  `{seed_count}`, `{tier}` are substituted.
- `seed_count` defaults to 1000 if omitted; set `0` for no seeds. `prepare_node.py`
  allocates a collision-free fresh local nonofficial block in
  `1600000000-1999999999` unless `seed_base` is supplied, scans the ledger and
  discovery artifacts, and refuses overlaps. Official confirmation seeds are
  never allocated here; use `harness_support.py seed-reserve` for those.
- `tier` accepts `0`, `1`, `2`, or `all`; `--stage NAME` selects by stage name.
- Stage failures/timeouts are recorded in `state.json`/`completion.json`; logs
  remain on disk and are never printed in full into the model context.

## Verdict JSON (`mitsake-node-result/v1` input)

```json
{
  "schema": "mitsake-node-result/v1",
  "node": "A133",
  "decision": "promote_tier2",
  "tier": 1,
  "summary": "Tier 0 pass ...; Tier 1 rule fired ...; Tier 2 pending.",
  "metrics": {"delta_spread": 2.42, "ci95": [-0.47, 5.34], "delta_mp": 0.0237},
  "checks": {"parity": "pass", "clock_overrun_ms": 0.0},
  "seed_ranges": [[1545000001, 1545000300]],
  "artifacts": ["docs/research/discovery/A133_TIER01_PREREG_2026-12-29.md",
                "docs/research/discovery/A133_TIER01_RESULTS_2026-12-29.json"]
}
```
Recognized `decision` mappings (or pass an explicit `tree_status` in
`success|fail|inconclusive|stopped|blocked|excluded|running`):
- `promote_tier2` → node stays `running` (Tier 1 promotion is not `success`).
- `prune_tier1_futility` / `fail_tier1` → `fail`, tier 1: summary is prefixed
  `FAILED - Tier 1 (pruned at Tier 1; not a Tier 2 strength failure).`
- `fail_tier2` / `tier2_fail` → `fail`, tier 2.
- `success` / `success_tier2` → `success` (rejected if `tier == 1`; only Tier 2
  may mark success).
- `inconclusive*` → `inconclusive`; `blocked*` → `blocked`;
  `stopped*` / `pre_run_stop` → `stopped`.
Artifacts must exist under the repository root. Do not include pasted logs;
metrics/checks stay scalar/short arrays and the result JSON is the single
machine source of truth.

## Verification and token instrumentation

```powershell
# One-call targeted checks (syntax + focused pytest + commit policy):
& $py docs\research\tools\harness_check.py --py docs/research/tools/foo.py `
    --js observability/static/app.js --pytest docs/research/tools/tests/test_foo.py `
    --policy-message "feat(harness): ..." --json

# Read-only token ledger from local OpenCode DB (per session/day/phase/node/turn):
& $py docs\research\tools\token_ledger.py --session <ses_id> --by phase
& $py docs\research\tools\token_ledger.py --sessions 5 --json
```
Use `token_ledger.py` to verify reductions (turns, attended context, compactions,
polling/execution/bookkeeping phase shares) rather than re-reading raw logs.

## Model I/O budget

- Prefer one lifecycle command over multi-step manual tree/artifact/commit edits.
- Never dump `experiment_tree.json`, `messages.jsonl`, panel JSON, progress
  JSONL, or logs into context; use briefs, status JSON, and artifact paths.
- Incremental orchestration reads use `orchestrate.py events --after-seq`;
  bounded evidence lookups use `research_evidence.py`/`harness_support.py`.
- Batch related checks in one `harness_check.py` call; final replies <300 tokens.
- Keep full policy in `AGENTS.md`/`CONSTRAINTS.md`/`TASK.md` authoritative; this
  document only adds deterministic tooling and never weakens a gate or policy.
