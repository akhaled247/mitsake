# M-1032 — root trial-allocation / search-budget policy audit (pre-invoke)

**Date:** 2026-12-13  
**Cycle:** M-1032  
**Outcome:** **NO_DISTINCT_IMPLEMENTATION_POLICY** — proceed to bounded root trial-uncertainty diagnostic.

## Mandated exclusions (not re-tested this cycle)

| ID / family | Mechanism | Status |
| --- | --- | --- |
| EX-199 / M-1009 | `depth2_trial_rebalance_top_k=4` inverse equity-gap reallocation | Falsified / duplicate |
| M-961 / session BAI | `serial_top_two_ids_gk16` IDS + GK16 early stop | Closed NOT_SUPPORTED |
| M-996 | Macondo **6×64** vs **6×4** coarse trial budget | Closed NO ADVANCE |
| M-1030 / M-1031 | Near-score root **admission** (not allocation) | Closed GATES_FAILED / telemetry incomplete on M-1031 root-id census |
| `paired_sequential_halving` / `wide_paired_sequential_halving` / `parallel_paired_sequential_halving` | Fixed-total ceil-halving with paired opponent racks per stage | M-756–M-760, M-907+, EX-286; closed Macondo/local courts |
| `ucbv_root` / `uniform_total` | Variance-aware UCB-V vs round-robin | EX-260 draw-conditioned court |
| `puct_root` | PUCT root visits | EX-228/229 |
| `move_stability` | Clock policy (EX-277), not visit allocator | M-1026 failed |
| M-1020 symmetric dedup | Root support primitive | Same family as M-951–M-959 |

## Example policy in owner brief

> Fixed-total-budget adaptive racing using paired per-root variance and a predeclared deterministic allocation schedule.

**Verdict:** **Not distinct.** This describes existing `paired_sequential_halving` / `balanced_equal_budget_halving_schedule` / `parallel_paired_sequential_halving` (common rack within stage, eliminate by mean, exact **k×trials** budget). Documented in M-906/M-907 prereg (Karnin et al. 2013). UCB-V (`ucbv_root`) already adapts by **empirical variance** at fixed **T** trials (EX-260). Equity-gap reallocation (`depth2_trial_allocation`) is EX-199, excluded.

No unclosed allocator remains that (a) holds total trials fixed at **12×64**, (b) uses paired/common racks, and (c) differs materially from halving, UCB-V, PUCT, top-4 rebalance, or BAI.

## M-1031 telemetry note

M-1031 matched **768** full trials/arm but preregistered root-id census was **unwired** for new pools; do not treat empty `depth2_candidate_root_ids` as missing work.

## Authorized M-1032 route

**Diagnostic only:** fresh fixtures **103210007–103210117**; seedless oracle + bootstrap rank-error for **8** vs **64** effective samples per root; nominate next **non-allocator** or **materially new** implementation path. No `SearchAgent` treatment; no engine change.