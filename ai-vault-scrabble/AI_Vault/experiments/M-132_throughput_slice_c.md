# M-132 — Throughput slice C (opponent pool hoist)

**Session:** S-RUNG13-SERIAL-B / M-132 (2026-10-24)  
**Git:** `4818b79` (dirty)  
**Spec:** `M-131_throughput_slice_c_go_no_go.md` (**GO**)

## Change

`scrabble_native/src/search.rs`:

- `expand_unseen_pool` — build tile list once per decision.
- `sample_opponent_from_pool` — clone template, shuffle, take (same semantics as prior `sample_opponent`).
- `search_choose_depth2` — one `opponent_pool` for all trial/candidate `sample_opponent_from_pool` calls (pair and non-pair paths).

Depth-1 `search_choose` still uses `sample_opponent` (per-call expand).

## Build / tests

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m maturin develop -q
python -m pytest --tb=line --override-ini addopts= -q
```

**Result:** **368 passed**, 1 skipped (2026-10-24).

## Next

**M-133** — re-profile vs `M-130_profile_*.json`.
