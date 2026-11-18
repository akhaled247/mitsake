# M655 results: game-level search-credit bank

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (streak 2). **Disposition:** first run invalid due Python fallback; corrected fresh-root Rust run passed integrity but failed both registered resource gates. No playing-strength, Macondo, EX-182, or promotion inference.

## First-run invalidation

The original held-out run used `isolated_trial_sampling=True`, which makes `SearchAgent._rust_rollout_eligible()` false. It silently ran the Python fallback. All 20 rows had zero native-call and cap-meter telemetry. The initial analyzer overlooked this and reported a 2.85x work ratio; that figure and its `PASS` classification are invalid. Preserve those files as an evaluator failure. Retire held-out local roots 65520006-65520010; they were not reused.

The repository diversity policy's correctness-repair exception was recorded before retry. The corrected evaluator disables isolated sampling, creates a fresh identically seeded agent per paired root, asserts Rust eligibility, and requires positive native and cap-meter telemetry. A redundant `root_legal_moves` stats check then caused a pre-output stop; native stats do not populate that field. The frozen-root audit already independently regenerated and counted legal NWL23 moves. No arm summary was written or inspected at that stop. This audit-only check was removed under a second recorded correction; the unchanged roots were re-frozen against v2 source. No thresholds or search mechanisms were tuned from either failed attempt.

## Corrected retry1 cohort and result

The retry used fresh local Greedy-vs-Greedy root seeds 65520101-65520110: five generator/integrity games and five held-out streams, four public NWL23 roots per game (20 held-out roots). The root audit passed. Each arm used Rust depth-2, 12 candidates, 8 requested trials, the same union candidate set, exact M654 cap-meter charges, 1,200ms per-root credit, and a 6,000ms hard cap. The treatment used cap-fill only when it had positive prior bank. No Macondo seeds or labels were accessed.

| Measure, 20 held-out roots | Fixed-cap control | Credit-bank treatment |
|---|---:|---:|
| Full depth-2 trials | 2,302 | 3,000 |
| Trial ratio | — | **1.303x** (registered target: >=1.5x) |
| Fallback depth-1 trials | 282 | 197 |
| Cap hits | 6 | 10 |
| Cap-meter elapsed | 19,036.369ms | 22,483.369ms |
| Native-call wall | 19,858.626ms | 23,210.181ms |
| Cap-meter overruns | 6 decisions | 10 decisions |
| Treatment sequences ending in debt | — | **2/5** |

Treatment-minus-control full-trial counts by seed were `[23, 26, 338, 15, 296]` (mean +139.6, range +15 to +338). Treatment used seven cap-fill decisions. Ending balances for held-out treatment groups were +255.534, +700.737, +589.025, **-16.576**, and **-12.090ms**. The aggregate treatment charge stayed below the aggregate 24,000ms credits, but the preregistration requires each game's ledger to end nonnegative; two groups violated that gate. The full-trial ratio also missed 1.5x. Integrity and all per-decision native/cap-meter checks passed.

## Interpretation

This is a **valid resource-mechanism gate miss** for the preregistered fixed-96-trial-when-bank-nonpositive / cap-fill-when-positive controller. It buys more completed depth-2 work than the fixed-cap control on this cohort, but not the registered 1.5x amount and not with nonnegative per-game ledgers in every sequence. Treat the exact controller as unsuccessful under its frozen gate. Do not retune its trigger, credit, cap, or advancement threshold on these roots. The outcome does not falsify game-level compute allocation generally, and it says nothing about playing strength: future roots were exogenous Greedy games, moves were not applied to continue the streams, and no move-value oracle or match result was measured.

The large between-game variation (+15 to +338 trials) and small but repeated end-of-stream debts suggest two separate questions for future work: which public position features predict useful incremental work, and whether unavoidable operation/finalization overrun can be bounded tightly enough for a strict per-game cap. The next substantive hypothesis must come from a fresh three-family slate and use a primary family other than Compute, which has now reached a streak of two. EX-182 and production defaults remain unchanged.

## Reproduction

The valid retry sequence used the v2 implementation and root freezes, then ran the retry evaluator and read-only analyzer. Exact commands and frozen hashes are listed in the retry1 records. The original invalid run and both pre-output corrections remain archived; do not rerun or pool the retired roots.
