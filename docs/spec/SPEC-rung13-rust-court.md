# Spec: Rung 13 rust court improvements

**Status:** Draft v1 (2026-10-23) — owner-approved via planning session  
**Initiative:** `NWL23-MACONDO-ELITE` · **Phase:** `S-RUNG13-RUST-COURT`  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)  
**Plan:** [`tasks/plan.md`](../../tasks/plan.md) § *S-RUNG13-RUST-COURT*

## Objective

Improve **simming (rung 13) strength** while keeping the **EX-182 rust lead court** (depth-2 @ **1200 ms**, k=12, trials=8, `equity_score_union`, `max_score` reply unless a prereg explicitly changes reply). Close the gap between **Python-only** experiments (EX-185/188) and **production rust** search.

## Assumptions

1. **Frozen ms cap** remains **1200** for paired panels unless this spec is amended.
2. **One knob per `EX-###`**; fresh seeds registered before prereg.
3. **No** bare ms/trials fishing on EX-166-class courts (`D-NWL23-SIM-HALT-CONFIRM`).
4. **M-20+** (rungs 14–18) stays deferred until rung 13 **`significant_win`** on confirm.
5. Simming panels: `$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'` (or 900 if timeouts recur).

## Success (phase exit)

- Rust **`depth2_equity_gap_max`** supported without disabling `_rust_rollout_eligible()` (or explicit no-go memo).
- **Go/no-go** on rust **`level5_mix`** reply in depth-2 trials (spike memo); if go, one preregistered **EX-192** SC-RUN vs `macondo-simming`.
- At least one strength panel **EX-191** (equity gap on rust court) with results md + JSON.
- Optional **EX-192** if rust reply ships; else documented blocker.
- `python -m pytest` exit 0; vault checkpoint; rung 13 status updated (CLEARED only on adoption bar — not required for phase exit).

## Out of scope

- Champion default promotion without adoption criteria
- M-99 offline calibration implementation
- GADDAG / root depth N > 2
- Raising `search_rollout_depth_ms_cap` as primary hypothesis

## Frozen lead court (baseline)

| Parameter | Value |
| --- | --- |
| Engine | `SCRABBLE_ENGINE=rust` |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_candidates` | 12 |
| `search_trials` | 8 |
| `search_candidate_pool` | `equity_score_union` |
| `search_reply_eval` | `max_score` (unless EX prereg changes) |
| `search_rollout_utility` | `legacy` |

## Verification

```text
cd ai-vault-scrabble
python -m pytest --tb=line --override-ini addopts= -q
```
