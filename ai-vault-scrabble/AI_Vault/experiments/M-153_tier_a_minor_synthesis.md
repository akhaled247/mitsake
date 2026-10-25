# M-153 — Tier A minor overhauls synthesis

**Phase:** `S-TIER-A-MINOR` **DONE** (2026-10-24)  
**Spec:** [`SPEC-mitsake-ladder-supremacy.md`](../../../docs/spec/SPEC-mitsake-ladder-supremacy.md) Tier A  
**Rung 13:** **BLOCKED** (unchanged — no strength SC-RUN in this phase)

## Delivered (M-145–M-152)

| Task | Artifact | Note |
| --- | --- | --- |
| M-145 | `scripts/game_timeline_replay.py`, `M-145_game_timeline_schema.md` | Smoke **22** turns, seed `20263571` |
| M-146 | `M-146-ex196-batch.jsonl` (**8** seeds), inflection memo | Swings **117–323** spread points |
| M-147 | `M-147_determinism_replay_contract.md`, dual-run smoke | **FAIL** — diverge ply 8 on `20263571` |
| M-148 | `M-148_bench_velocity_go_no_go.md` | **GO** memo-only for parallel `ex043` workers |
| M-149 | `M-149_trace_jsonl_schema_v2.md`, `--schema-v2` harvest | Top-k static equity |
| M-150 | `M-150-v2-batch.jsonl` (**8** rows) | 2 loss games × 4 positions |
| M-151 | `M-151_pair_trial_parity.md`, tests | EX-182 + `pair_trial_samples` rust-eligible |
| M-152 | `M-152_endgame_parity_timeline_memo.md` | Late-phase drops on wins/losses |

## Science outcomes

1. **Observability:** Turn timelines + v2 traces exist; inflection is **not** opening-only (late ply drops on several seeds).
2. **Determinism:** Full Macondo replay is **not** bit-stable on a fixed seed — offline batches must be single-run artifacts with pinned opponent version.
3. **Bench velocity:** Search ≈ half wall on EX-196 rows; parallel games is the only large R&D speed lever (not shipped).
4. **Strength:** Tier A explicitly **did not** clear rung 13; EX-182 court unchanged.

## pytest

```text
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

**376 passed**, 1 skipped (2026-10-24, `.venv`).

## Recommended Tier B entry slice (owner pick)

Per capability map build order, **search-core (B1)** is the highest-leverage next LOOP — rust-unified stochastic reply / belief-aware rollouts — **after** owner accepts M-122-scale cost or scopes a **narrow rust reply port** with parity fixtures.

**Alternate first slice:** **B2 effort-allocation** if owner wants cap-hit reduction on M-146 inflection plies before another reply-model bet.

**Do not** auto-start Tier B SC-RUN or change EX-182 defaults without new `EX-###` + prereg.

## Ops

- Timeline batch: `game_timeline_replay.py --max-games N`
- Trace v2: `m99_trace_harvest.py --schema-v2`
- Dashboard: `scripts/ops_dashboard/server.py` (Ladder roadmap)
