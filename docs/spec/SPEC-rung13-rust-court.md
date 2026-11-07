# Spec: Rung 13 rust court improvements

**Status:** Owner-amended v2 (2026-10-31) — separate exploration and promotion lanes
**Initiative:** `NWL23-MACONDO-ELITE` · **Phase:** `S-RUNG13-RUST-COURT`  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)  
**Plan:** [`tasks/plan.md`](../../tasks/plan.md) § *S-RUNG13-RUST-COURT*

## Objective

Improve **simming (rung 13) strength**. Keep EX-182 as the frozen **promotion reference court** while allowing broader, higher-budget exploration under [`RESEARCH-EXPLORATION-POLICY.md`](RESEARCH-EXPLORATION-POLICY.md). Close the gap between **Python-only** experiments (EX-185/188) and **production Rust** search.

## Assumptions

1. The **promotion reference court** remains EX-182 at **1200 ms**; exploration may use up to **6000 ms** and alter depth, candidate/trial allocation, and multiple coordinated policy components.
2. Each experiment states one coherent hypothesis and its component package; fresh seeds are registered before use.
3. Exploration compute sweeps are allowed. Report treatment and control at the same compute budget and label high-budget-only gains.
4. **M-20+** (rungs 14–18) stays deferred until rung 13 **`significant_win`** on the promotion confirm.
5. Simming panels: `$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'` (or 900 if timeouts recur).

## Success (phase exit)

- Rust **`depth2_equity_gap_max`** supported without disabling `_rust_rollout_eligible()` (or explicit no-go memo).
- **Go/no-go** on rust **`level5_mix`** reply in depth-2 trials (spike memo); if go, one preregistered **EX-192** SC-RUN vs `macondo-simming`.
- At least one strength panel **EX-191** (equity gap on rust court) with results md + JSON.
- Optional **EX-192** if rust reply ships; else documented blocker.
- `python -m pytest` exit 0; vault checkpoint; rung 13 status updated (CLEARED only on adoption bar — not required for phase exit).

## Out of scope for the promotion court

- Champion default promotion without adoption criteria
- M-99 offline calibration implementation
- GADDAG / root depth N > 2
- Treating a high-budget exploration result as an EX-182 promotion result

## Frozen promotion reference court (baseline)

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

The reference values above are frozen for formal promotion comparisons. They do not restrict the exploration lane. EX-239 remains governed by its own frozen preregistration because it predates this amendment.

## Exploration budget and timebox

Follow [`RESEARCH-EXPLORATION-POLICY.md`](RESEARCH-EXPLORATION-POLICY.md): up to 6,000 ms per Mitsake decision, up to 8 hours of agent effort per hypothesis, a five-game screen capped at 2 hours, and an eligible 20-game exploration confirm capped at 4 hours. Partial panels are incomplete evidence. The unchanged promotion gate remains mean spread ≥ +8 with 95% CI lower bound > 0 on the registered confirm.

## Verification

```text
cd ai-vault-scrabble
python -m pytest --tb=line --override-ini addopts= -q
```
