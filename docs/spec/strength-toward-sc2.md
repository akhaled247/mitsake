# Spec: Strength toward SC-2 (post EX-043)

**Status:** Approved v1 (2026-10-17) — owner sign-off in-thread (S2-1)  
**Parent:** [`scrabble-strength-initiative.md`](scrabble-strength-initiative.md)  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)

## Objective

Increase **playing strength** of champion `SearchAgent` using vault-disciplined experiments toward **strongest-engine** status (beat Macondo through the hardest feasible rungs).

**North star (mitsake):** **OSS / engine supremacy** — significant wins on the Macondo ladder (NWL23; see [`tasks/plan.md`](../../tasks/plan.md)), with paired **depth-2 vs depth-1** panels per rung to choose search depth.

**Guardrail (SC-INT):** Heuristic held-out prefix on **new seeds** when testing a change that might regress internal play; kill if mean spread collapses vs champion baseline. Heuristic improvement is **not** required for external ladder advancement.

**Not in scope:** Re-running EX-036 `max_equity`, retuning HY-001, depth-2 40-game without new prereg + runtime gate, claiming P0/P1 guard panel as OSS win, importing OSS source.

## Assumptions

1. Champion remains `champion-guarded-legacy-depth1` until a new adoption record.
2. Macondo harness from EX-043 is frozen; OSS reruns use `scripts/ex043_macondo_panel.py` + new seeds only.
3. **One intervention per `EX-###`**; default changes only via adoption bar.
4. Primary hypothesis lane **first:** simulation budget (`trials` / `candidates` / optional paired racks). Depth-2 is a **second lane** (separate EX) if lane 1 is rejected at runtime or prefix gate.

## Commands

From `ai-vault-scrabble/`:

```text
# Floor gate
python -m pytest --tb=line --override-ini addopts= -q

# Heuristic panel (champion reproduce)
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261601 --json-out AI_Vault/experiments/panel.json

# Strength panel with seed guards (when script exists)
python scripts/run_strength_panel.py --help

# OSS prefix (only after internal prefix pass — new EX prereg)
python scripts/ex043_macondo_panel.py --base-seed <NEW> --games 10 --json-out AI_Vault/experiments/bench-external/<artifact>.json --overwrite

# Macondo CGP compat smoke (unchanged)
python scripts/validate_macondo_cgp_compat.py --seed 20261701
```

## Project structure (touch points)

```text
ai-vault-scrabble/
  scrabble_engine/agents.py      # SearchAgent kwargs (no silent default promotion)
  scripts/run_strength_panel.py  # Panel runner + forbidden seeds
  scripts/ex044_*.py             # New experiment runner (TBD in prereg)
  tests/test_*                   # Guards for CLI/seeds/config
  AI_Vault/experiments/          # Prereg, JSON, results md
docs/plan/benchmark-seeds.md     # New held-out blocks per EX
```

## Testing strategy

| Concern | Level | Verify |
| --- | --- | --- |
| Seed guards, CLI | Unit | `tests/test_run_strength_panel.py`, `tests/test_bench_external.py` |
| Mechanism | Unit/integration | Existing search tests; no strength claim from unit alone |
| Strength | Prefix 10 → main 40 | `match_eval` or `run_strength_panel`; artifact JSON + results md |
| OSS | Prefix 10 | `bench-external/*.json` + W–D–L, mean, CI, wall, HEAD, lexicon |

## Boundaries

### Always

- Prereg before prefix/main; register seeds in `benchmark-seeds.md`.
- Log git `HEAD`, agent kwargs, wall time in JSON.
- Run full pytest before claiming gate pass.

### Ask first

- Champion default promotion.
- Combined wall-time ceiling changes after seeing timings.
- Second parallel hypothesis lane (depth-2) while EX-044 is open.

### Never

- Weaken `CONSTRAINTS.md` or delete tests to pass gates.
- Mix interventions in one EX id.
- OSS main (20 games) without prefix mean spread > 0.

## Success criteria

| ID | Criterion | Measurement |
| --- | --- | --- |
| **SC-INT** | Internal signal | New EX: 10-game prefix vs heuristic, **new seeds**; kill if mean spread ≤ champion baseline on same seeds; adopt path if ≥ +5 spread per parent spec fast-path **or** full SC-1 bar on 40-game |
| **SC-2** | OSS / engine leadership | Prefix 10 vs Macondo rung: **significant_win** per S4 (mean ≥ +8, CI lower > 0); paired depth compare per [`tasks/plan.md`](../../tasks/plan.md) |
| **SC-RUN** | Runtime | Prefix projects 40-game combined wall ≤ 1200 s (vault); else STOP_AT_RUNTIME_GATE |

## Open questions (owner)

Defaults locked for S2 (owner thread 2026-10-17 unless overridden):

1. **OSS-only bet:** **No** — require SC-INT prefix continue or adoption before EX-046 OSS prefix.
2. **Lane 2:** **Sequential** — EX-045 only after EX-044 REJECT or runtime STOP (not parallel with EX-044).

## Addendum v2 (2026-10-18, S3 complete)

- **OSS:** EX-048 (+11.5 / +24.1) and **EX-049** confirmation (+47.0, CI lower +21.0 on 40 games, `20261901+`). See `docs/spec/strength-phase-s3.md`.
- **Engineering:** Rust depth-2 rollout mechanism (S3-D2); strength match not run — use **EX-050** prereg when pursuing HY-016 on rust path.
