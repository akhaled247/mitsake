# Spec: Engine core v2 (general strength under time caps)

**Status:** Approved v1 (2026-10-23, owner pre-approval)  
**Initiative:** `NWL23-MACONDO-ELITE` · **Phase:** `S-ENGINE-CORE-V2`  
**Capability map:** [`CAPABILITY-MAP-engine-core-v2.md`](../../CAPABILITY-MAP-engine-core-v2.md)  
**Intent:** [`intent/scrabble-ai.md`](../intent/scrabble-ai.md)  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)

## Assumptions (proceed unless corrected)

1. **NWL23** remains the formal lexicon; ENABLE panels are legacy guardrails only.
2. **Paired study caps** stay at the EX-182 class (~**1200 ms** per-decision rollout cap) unless this spec is amended.
3. **Simming** (`macondo-simming`) is a **regression / stress** opponent in M-115—not the primary optimization target; no opponent-specific reply fitting in this phase.
4. **Frozen lead court** for profiling and panels unless a task explicitly preregisters a **single** knob change (`EX-###`).
5. Macondo remains **external process only**; no importing Quackle/Macondo source.

## Objective

Deliver measurable progress toward **style-independent engine strength**: better move choice and more effective search **per millisecond**, validated on **non-simming** formal ladder rungs first, then optional simming diagnostic—without another multi-task simming exploit tail.

**User:** Project owner and agents running vault-backed benchmarks.

**Success (phase exit, M-117):**

- M-110 artifact identifies the **binding bottleneck** (gen vs rollout vs Macondo wall) on EX-182-class kwargs.
- M-111 records **GADDAG go/no-go** against **D-003/D-008** thresholds.
- Throughput path (M-112–M-113) shows **documented** speedup on fixture and/or whole-game wall vs baseline, **or** explicit “no-go” with no code churn.
- M-114–M-116: one **general** search hypothesis preregistered as **EX-190** (ids may shift; register seeds first).
- **Promotion rung** SC-RUN + optional 10g confirm on **`macondo-hasty-cgp`** or **`macondo-level5-prob`** (frozen EX-182 court + one declared knob)—**not** required to clear simming.
- Simming SC-RUN in M-115 is **diagnostic only** if non-simming SC-RUN mean **> −40**.
- Full pytest exit 0; checkpoint + `AGENT_CURRENT.md` updated; rung 13 may remain **BLOCKED**.

## Tech stack

- Python 3.11+ (`ai-vault-scrabble/scrabble_engine`)
- Rust extension `scrabble_native` (`SCRABBLE_ENGINE=rust` default)
- Macondo v0.13.8 pinned opponent (see `docs/plan/benchmark-opponents.md`)

## Commands

From `ai-vault-scrabble/`:

```text
# Unit gate (every session that touches code)
python -m pytest --tb=line --override-ini addopts= -q

# Profile (M-110 — extend or run existing scripts)
python scripts/profile_union_court_cap_hits.py
python scripts/profile_search_three_positions.py

# External panel (after prereg md exists)
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
python scripts/ex043_macondo_panel.py --experiment-id EX-190-SCRUN --base-seed 20263501 --games 4 \
  --macondo-opponent macondo-hasty-cgp \
  --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 \
  --search-candidate-pool equity_score_union \
  --json-out AI_Vault/experiments/bench-external/EX-190_scrun_20263501_4games.json --overwrite
```

## Project structure

| Path | Role |
| --- | --- |
| `scrabble_engine/agents.py` | `SearchAgent`, candidate ranking |
| `scrabble_native/` | Rust movegen, search, exact endgame |
| `scripts/profile_*.py` | Throughput / cap-hit profiling |
| `scripts/ex043_macondo_panel.py` | Ladder panels |
| `AI_Vault/experiments/` | Prereg, results md, bench JSON |
| `docs/plan/benchmark-seeds.md` | Seed blocks (register before prereg) |
| `tasks/plan.md`, `tasks/todo.md` | Phase plan and session tasks |

## Code style

Match existing `scrabble_engine` patterns: typed Python, small helpers, one **EX-###** knob per strength experiment, evidence in vault files—not drive-by default changes.

## Testing strategy

- **Red-green** for any throughput or search behavior change: pytest in `ai-vault-scrabble/tests/`.
- **Enumerator parity** if movegen changes (see D-003).
- **Strength:** prereg md → JSON → results md with **mean spread (95% CI)**.
- No promotion from SC-RUN alone; confirm 10g only per prereg STOP rules.

## Boundaries

**Always:**

- One knob per `EX-###`; register seeds in `benchmark-seeds.md` before prereg.
- Report spread + 95% CI for any panel.
- Run pytest before session exit when code changed.

**Ask first:**

- Champion **default** / `CHAMPION_REGISTRY` change.
- New dependency (e.g. GADDAG builder crate).
- Relaxing ms cap or `CONSTRAINTS.md` thresholds.

**Never:**

- Import Quackle/Macondo source.
- Multi-knob court fishing on simming spreads.
- Implement M-99 calibration pipeline inside this 8-task phase.
- Claim ladder clear without `significant_win` per `CONSTRAINTS.md` / vault classifiers.

## Frozen reference court (profiling baseline)

**EX-182-class** (unless task says otherwise):

- `search_rollout_depth=2`, `search_rollout_depth_ms_cap=1200`
- `search_candidates=12`, `search_candidate_pool=equity_score_union`
- `search_trials=8`, `reply_eval=max_score`, `rollout_utility=legacy`
- `SCRABBLE_ENGINE=rust`

## Seed block (engine core v2)

| EX | Purpose | Base seed | Panel |
| --- | --- | --- | --- |
| EX-190 | General search knob (M-114+) | `20263501` | SC-RUN 4g `20263501`–`20263504`; confirm 10 `20263501`–`20263510` if SC-RUN mean **> −40** |
| — | Simming diagnostic (M-115 optional) | `20263511` | SC-RUN 4g vs `macondo-simming` only if non-simming SC-RUN not crushed |

(Register in `benchmark-seeds.md` before M-114 prereg.)

## Open questions

| # | Question | Default |
| --- | --- | --- |
| OQ-E1 | Promotion rung for M-115: HASTY CGP vs level5-prob? | **`macondo-hasty-cgp`** (formal rung 1b); level5 if HASTY SC-RUN crushed |
| OQ-E2 | GADDAG vs Rust-only throughput? | **M-111** decides from M-110 profile |
| OQ-E3 | Which general knob for EX-190? | **M-114** proposes one; examples: rollout utility, conservative prune spec, default union k—**not** `level5_mix` simming package |
