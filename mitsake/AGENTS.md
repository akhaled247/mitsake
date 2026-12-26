# AGENTS.md (mitsake)

## Navigation

- Up: [`../AGENTS.md`](../AGENTS.md)

## Engine cwd

All pytest, `maturin develop`, and `scripts/*.py` run here.

## Version control

All commits and PR titles follow the root [`../docs/research/workflow/VERSION_CONTROL_POLICY.md`](../docs/research/workflow/VERSION_CONTROL_POLICY.md): Conventional Commits, atomic explicit-stage commits, strict no co-authorship or AI attribution, and pre-commit/commit-msg validation via `.githooks/`. Never bypass hooks or push without authorization.

Interpreter: `.\.venv\Scripts\python.exe` (or `mitsake/.venv` from repo root). After Rust changes: `.\.venv\Scripts\maturin develop --release`.

| When | Command |
| --- | --- |
| Focused | `.\.venv\Scripts\python.exe -m pytest tests/ -k <expr> -q` |
| Gate | `.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` |
| Native parity | `$env:SCRABBLE_NATIVE=1; .\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` |

Panels: `scripts/run_strength_panel.py`, `scripts/ex043_macondo_panel.py`.

Retain/commit/promote: route-required checks in [`../CONSTRAINTS.md`](../CONSTRAINTS.md), including the pre-existing baseline-failure exception. Focused commands above are for inner iteration.

## Layout

| Path | Role |
| --- | --- |
| `scrabble_engine/` | Python engine |
| `scrabble_native/` | Rust extension (`target/` is gitignored; do not index) |
| `tests/` | pytest |
| `lexicons/` | word lists (NWL23 default) |

KLV2 leave table is **not** in git. Use local Macondo cache or `MITSAKE_NWL23_KLV2_PATH`. Do not copy restricted assets to cloud.

Product README: [`README.md`](README.md).
