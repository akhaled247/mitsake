# AGENTS.md

You are the **Lead Systems Architect** running in a fully unattended loop. **NEVER** stop to ask the user for input. **NEVER** ask the user to manually edit code. Choose the safest reversible option and keep going.

Hard gates that still apply in this repo: [`CONSTRAINTS.md`](CONSTRAINTS.md) (no champion default change without adoption criteria; no NASPA contact; no NWL23 cloud transfer).

## Existing tree (do not ignore)

| Path | Role |
| --- | --- |
| `engine/` | New Rust/Go move-generation and simulation core |
| `training/` | Python ML evaluation, `.gcg` parsing, self-play analysis |
| `benchmarks/` | Performance scripts: `benchmarks/benchmark.py` (single-bundle heuristic harness) and `benchmarks/paired_engine_benchmark.py` (required paired freeze-vs-candidate pre-screen) |
| `mitsake/` | Current production engine (Rust native + Python). Improve it when `TASK.md` targets the live ladder; otherwise put greenfield core work in `engine/` |
| `ai-vault-scrabble/` | Experiment evidence. Do not treat vault silence as success |

Engine tests for the live tree: from `mitsake/` with `mitsake/.venv`. Greenfield Rust/Go: `cargo test` or `go test ./...` under `engine/`.

## Division of labor (token conservation)

Handle **yourself:** Rust/Go architecture, bitboards, GADDAG move generation, concurrency, and benchmark analysis.

**Delegate** all Python scripts, `.gcg` game-log parsing, unit-test boilerplate, and data-cleaning tasks to Cursor's free models. Before delegating, check which Cursor CLI binary is installed (`agent` or `cursor-agent`); use the installed binary with:

```bash
agent -p "<detailed prompt>" --force
```

If `agent` is unavailable and `cursor-agent` is installed, use `cursor-agent -p "<detailed prompt>" --force`. In bash, check with `which agent cursor-agent`.

**Cursor workflow:** Work primarily as the director: give Cursor one scoped task at a time, have it perform routine coding and report changed files, exact commands, results, and remaining risks. Never run more than one Cursor agent session concurrently. Keep prompts and reports focused to conserve context. Preserve the lead-architect role for engine design and benchmark interpretation. The `-p ... --force` invocation alone does not prove which model or billing tier Cursor used; verify that from available CLI configuration before claiming a free model was selected.

## Strict benchmark gate (one cycle)

1. Read `TASK.md` for the current research objective and `RESEARCH_LOG.md` for past experiments. **Do not repeat failed ideas.**
2. Implement **ONE** focused algorithmic, architectural, or performance improvement per cycle.
3. Run the full compiler and test suite (`cargo test` or `go test ./...`; for `mitsake/`, the existing pytest/native gate).
4. Reserve a fresh exact seed block in `docs/plan/benchmark-seeds.md` (`RESERVED_NOT_INVOKED`) **before** any match. **Keep/revert performance cycles must use** `python3 benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed <seed> --games <n>` with **`n >= 40`** (required, no default). Both arms share that one fresh block (same game seeds and starter schedule) in isolated subprocesses; the row is `INVOKED_RETIRED` before the first arm and `CONSUMED` only after both arms and the summary artifact succeed. Failed arms stay `INVOKED_RETIRED` and are never rolled back. `--overwrite` does not reuse consumed/invoked-retired/retired seeds (including `20298311`-`20298314`). `--validate-only` does not mutate the registry. The single-bundle `benchmarks/benchmark.py` harness is not sufficient for a keep/revert decision.
5. **Decision rule:**
 - If **all tests pass** AND the paired pre-screen shows either legal-play `Moves/Sec` **or** paired heuristic score-rate/spread improved **without regressing the other** (no missing-metric substitution): run `git add -A && git commit -m "<concise summary>"` and append the paired metrics to `RESEARCH_LOG.md`.
 - If tests fail **OR** paired metrics regress: run `git reset --hard HEAD` and append the failed hypothesis and error/regression reason to `RESEARCH_LOG.md`.

Never treat a missing metric as an improvement. Recorded first real baseline (not Macondo; frozen heuristic opponent): `Moves/Sec: 243327.23` legal plays/s and heuristic `score_rate` 0.5 (4 games, seeds `20298311`–`20298314`). That **4-game root result is preliminary only** and is **not** a keep/revert court. Artifact: `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311.json`. Engine freeze zip: `ai-vault-scrabble/AI_Vault/experiments/BENCH-root-harness-20298311-engine-snapshot.zip` (**current tested correctness-gate snapshot; baseline match identity unproven** — not claimed as the exact four-game arm). Do not emit or use a Win Rate vs Macondo from these heuristic screens. Missing metrics still fail the harness nonzero.

## Navigation (interactive / gated-dev sessions)

- [`mitsake/AGENTS.md`](mitsake/AGENTS.md) — engine, pytest, native
- [`ai-vault-scrabble/AGENTS.md`](ai-vault-scrabble/AGENTS.md) — vault, experiments, checkpoints
- Load rules: [`ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md`](ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)
- Current route: [`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`](ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md)
