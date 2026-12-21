# M-1032 — root trial uncertainty and best-move rank error (diagnostic)

**Experiment ID:** M-1032  
**Status:** CLOSED — diagnostic gates **pass** (2026-12-13). `M-1032_diagnostic.json`, closeout `M-1032_closeout.md`. **No** engine change.

## Audit disposition

`M-1032_source_allocation_audit.md` — **NO_DISTINCT_IMPLEMENTATION_POLICY** for root trial allocation this cycle. This diagnostic bounds whether sampling noise at realistic trial counts explains stable wrong-root selection; it does **not** authorize another halving/UCB-V/rebalance screen.

## Question

On fresh midbag positions with frozen **12**-root `equity_score_union` support, how often does an **8-trial-per-root** Monte Carlo estimate pick the wrong root versus a **32-rack held-out oracle** mean? Is the oracle leader margin small relative to sampling SE?

## Forbidden

- No engine/default changes; no treatment `SearchAgent` arm.
- No Macondo; no official seeds.
- No fixtures **103110xxx**, **103010xxx**, or prior M-1001–M-1031 cohort families.
- No re-run of excluded allocators (audit table).

## Fixtures (12)

`103210007`, `103210017`, …, `103210117` — `Game.new(seed)` then **4** greedy plies; require `bag_count ≥ 7`.

## Method (frozen)

1. Rank union roots with `equity_score_union`, then take the **first 12** (matched-cardinality serial spread court).
2. **Oracle:** for each root, **32** depth-2 spread utilities via `native_diagnostic_depth2_trial_value` on racks from `diagnostic_shared_trial_racks(fixture_seed ^ 0x1032B000)`.
3. Oracle best root = argmax oracle mean; oracle margin = mean(best) − mean(second).
4. **Bootstrap rank error:** **200** replicates; each replicate draws **8** racks with replacement from the 32 oracle values **per root**, forms sample means, picks argmax. Record `wrong_top1_rate` and mean absolute rank error vs oracle ordering.
5. **Reference 64-trial proxy:** one deterministic subsample — first **8** racks only (no bootstrap) for wall-clock bound; report same metrics at **n=8**.

No paired-screen control/treatment; no wall-cost gates.

## Gates (diagnostic)

1. `--validate-only` passes (lexicon, seed exclusions, audit + prereg hashes).
2. All **12** fixtures eligible (`bag ≥ 7`, ≥1 legal root).
3. **Uncertainty activation:** ≥ **6/12** positions with bootstrap `wrong_top1_rate ≥ 0.20` at **8** samples/root.
4. **Margin vs noise:** ≥ **6/12** positions with oracle margin `< 2.0 ×` leader sample SE (SE from **8** oracle racks, ddof=1).

**Disposition**

- Gates 3–4 pass → **AUTHORIZE_FUTURE_PREREG** for a **non-duplicate** mechanism (e.g. inner reply eval, belief draw, or a **new** allocation rule not in the audit table). Not automatic implementation.
- Fail → **NOMINATE_INNER_OR_EVAL** route; deprioritize another fixed-budget allocator retune.

## Artifacts

- Audit: `M-1032_source_allocation_audit.md`
- Runner: `mitsake/scripts/m1032_root_trial_uncertainty_diagnostic.py`
- Tests: `mitsake/tests/test_m1032_root_trial_uncertainty_diagnostic.py`
- Output: `M-1032_diagnostic.json`, `M-1032_diagnostic.md`, `M-1032_closeout.md`