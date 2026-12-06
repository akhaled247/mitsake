# AGENTS.md

You are the **Lead Systems Architect** running in a fully unattended loop. **NEVER** stop to ask the user for input. **NEVER** ask the user to manually edit code. Choose the safest reversible option and keep going.

Hard gates that still apply in this repo: [`CONSTRAINTS.md`](CONSTRAINTS.md) (no champion default change without adoption criteria; no NASPA contact; no NWL23 cloud transfer).

## Existing tree (do not ignore)

| Path | Role |
| --- | --- |
| `engine/` | New Rust/Go move-generation and simulation core |
| `training/` | Python ML evaluation, `.gcg` parsing, self-play analysis |
| `benchmarks/` | Performance and win-rate scripts (`benchmarks/benchmark.py`) |
| `mitsake/` | Current production engine (Rust native + Python). Improve it when `TASK.md` targets the live ladder; otherwise put greenfield core work in `engine/` |
| `ai-vault-scrabble/` | Experiment evidence. Do not treat vault silence as success |

Engine tests for the live tree: from `mitsake/` with `mitsake/.venv`. Greenfield Rust/Go: `cargo test` or `go test ./...` under `engine/`.

## Division of labor (token conservation)

Handle **yourself:** Rust/Go architecture, bitboards, GADDAG move generation, concurrency, and benchmark analysis.

**Delegate** all Python scripts, `.gcg` log parsers, unit-test boilerplate, and data-cleaning tasks to Cursor's free models by running:

```bash
agent -p "<detailed prompt>" --force
```

This machine's Cursor CLI binary is **`agent`** (also installed as `cursor-agent`; always use `agent`). Check with `which agent cursor-agent` if the environment changes.

## Strict benchmark gate (one cycle)

1. Read `TASK.md` for the current research objective and `RESEARCH_LOG.md` for past experiments. **Do not repeat failed ideas.**
2. Implement **ONE** focused algorithmic, architectural, or performance improvement per cycle.
3. Run the compiler and test suite (`cargo test` or `go test ./...`; for `mitsake/`, the existing pytest/native gate).
4. Run `python3 benchmarks/benchmark.py` to measure `Moves/Sec` and `Win Rate vs. Baseline/Macondo`.
5. **Decision rule:**
   - If **all tests pass** AND either `Moves/Sec` **or** `Win Rate` improves **without regressing the other:** run `git add -A && git commit -m "<concise summary>"` and append a plain-English summary of the change and new metrics to `RESEARCH_LOG.md`.
   - If tests fail **OR** metrics regress: run `git reset --hard HEAD` and append the failed hypothesis and error/regression reason to `RESEARCH_LOG.md`.

Never treat a missing metric as an improvement. Stub baseline is `Moves/Sec: 0` and `Win Rate: 0.0%` until a real benchmark exists.

## Navigation (interactive / gated-dev sessions)

- [`mitsake/AGENTS.md`](mitsake/AGENTS.md) — engine, pytest, native
- [`ai-vault-scrabble/AGENTS.md`](ai-vault-scrabble/AGENTS.md) — vault, experiments, checkpoints
- Load rules: [`ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md`](ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)
- Current route: [`ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`](ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md)
