# M-210 — Search-isolated replay contract

**Phase:** `S-SEARCH-CORE-REPLY-CAL`  
**Parent:** [`M-147_determinism_replay_contract.md`](M-147_determinism_replay_contract.md)  
**Spec:** [`IMPL-S-SEARCH-CORE-REPLY-CAL-phase4.md`](../../../docs/spec/IMPL-S-SEARCH-CORE-REPLY-CAL-phase4.md) § M-206

## Purpose

Macondo simming opponents are **stochastic across subprocess runs** (M-147 smoke: identical spread/move path fails on ply 8 while search may still be deterministic). Calibration harvest (M-207) needs a **search-seat** stability gate, not full-game bit identity.

## Mode

```text
python scripts/determinism_replay_smoke.py --seed <seed> --game-index <i> --search-isolated
```

| Field | Meaning |
| --- | --- |
| `harness_version` | **3** |
| `mode` | `search_isolated` |
| `search_moves_stable` | `run_a.search_moves == run_b.search_moves` |
| `pass` | Same as `search_moves_stable` |
| `full_game_pass` | Spread + moves (legacy M-147) |
| `opponent_variance_quarantined` | `true` |

## Pass criteria (calibration gate)

| Check | Required for M-207 |
| --- | --- |
| `search_moves_stable` | **Ideal** on smoke `20263571` / `game_index=0`; **2026-10-25 smoke FAIL** — see [`M-206_search_isolated_harness_results.md`](M-206_search_isolated_harness_results.md) |
| `full_game_pass` | Informational only |
| M-207 harvest | **Single-run** v2b on panel seeds; dual-run stability **not** a row-count blocker when documented |

## Pins

Same as M-147: `git_revision`, `maturin develop`, `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM`, Macondo/cgp_bot build hints in JSON artifact.

## Owner decision

Full dual Macondo **PASS** not required for this phase (2026-10-25).
