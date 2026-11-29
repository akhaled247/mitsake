# M759 preregistration: fixed-root parallel allocation comparison

**Status:** preregistered before M759 implementation. No M759 seed is reserved or consumed.

## Why this experiment

M758's data transport and CPU coverage passed, but its comparison was invalid: `equity_score_union` returned a variable number of roots. The uniform control evaluated all roots; paired halving ran only when the count happened to be exactly 12, otherwise it failed closed. The arms therefore differed in action support and total evaluations. M758 is descriptive only.

M759 isolates allocation on one common root set. Both arms rank with the existing `equity_score_union` procedure and use the same first 12 ranked roots. If fewer than 12 legal roots exist, both arms run zero depth-2 evaluations and return the same legal equity-top fallback. The control uses uniform 8 trials per root; the treatment uses the registered four-stage paired schedule. No changes to candidate ranking, evaluator, opponent model, objective, or production defaults.

## Hypothesis and falsifiers

**Hypothesis:** on exactly the same 12 candidate actions and 96 full depth-2 evaluations, staged paired allocation will reduce regret in competitive decisions enough to improve paired whole-game spread against pinned Macondo v0.13.9 SIMMING, without increasing Mitsake decision wall or game-total thinking time.

The mechanism is early shared-world screening of all 12 actions, followed by allocating the remaining shared worlds to survivors. Control and treatment both use the same fixed top-12 roots and budget. Treatment worlds are shared across active roots within each stage; control uses independent worlds per root.

Falsify or stop before seeds if root identity/order differs between arms, scheduled jobs differ from 96 on an eligible decision, inactive short-root states are not symmetric, deterministic replay fails, any illegal/fallback action occurs, worker accounting does not cover all 16 workers, or the M758-style dynamic-root mismatch remains. A valid but nonpositive two-cluster spread screen is not confirmation and must not be tuned on the same seeds.

## Frozen comparison

| Setting | Uniform control | Paired treatment |
|---|---|---|
| Allocator | `parallel_uniform_fixed12` | `parallel_paired_sequential_halving` |
| Candidate source | `equity_score_union`, first 12 ranked roots | Same |
| Trials parameter | 8 | 8 |
| Scheduled full evaluations when active | 96 | 96: stages 12×2, 6×4, 3×8, 2×12 |
| Rollout | depth 2, score/max-score, legacy transition, spread | Same |
| Clock | 6000 ms depth-2 cap | Same |
| Runtime | 16 workers on the 16-logical-CPU host | Same |
| Lexicon/opponent | NWL23; pinned Macondo v0.13.9 SIMMING | Same |

The treatment visit multiset by original root must be `[2,2,2,2,2,2,6,6,6,14,26,26]`; root order may map these visit counts differently according to stage ranking. Both allocators retain the same root list. If fewer than 12 roots exist, both record `allocator_active=false`, zero scheduled trials and the same legal equity-top fallback.

At the time cap, incomplete jobs use the existing legal depth-1 fallback and are counted separately from full depth-2 evaluations. The allocator must remain within the 6000 ms depth-2 cap. An active decision means exactly 12 root IDs and 96 scheduled candidate evaluations, whether values came from full jobs or fallback. An inactive decision means fewer than 12 roots and zero scheduled evaluations.

## Correctness and telemetry gates

Before reserving seeds:

1. On multiple reachable positions, compare exact ordered root IDs from both allocators; require the same first 12 `equity_score_union` roots.
2. Test exact 96-job budgets and treatment visit multiset, uniform `[8]×12`, deterministic replay, and equal fallback behavior when fewer than 12 roots are available.
3. Verify all 16 worker job counters are preserved through Rust, Python, game diagnostics and process records. For every active decision require root visits to sum to 96 and full plus fallback evaluations to equal 96.
4. Verify cap interruption returns a legal move, records active status and complete fallback accounting, and does not count a depth-1-only result as a full depth-2 evaluation.
5. Build the native extension; run focused M759 and relevant existing parallel/serial allocator checks. Freeze implementation, runner, panel collector, diagnostics, lexicon and binaries before seed reservation.

## Exploratory panel

Conditional on all Tier 1 gates, use official seeds 20297198 and 20297199, two seat-swapped games per arm and seed, eight games total. Reuse each seed only across the two arms within M759. Run one arm-seed cluster per collector process, one-shot with no retry/replacement. Frozen order:

1. `parallel_uniform_fixed12 / 20297198`
2. `parallel_paired_sequential_halving / 20297198`
3. `parallel_paired_sequential_halving / 20297199`
4. `parallel_uniform_fixed12 / 20297199`

Use the same pinned SIMMING configuration, live recursive process CPU accounting, 600-second helper watchdog and 1800-second cluster watchdog. Preserve initial racks and bag; later draws may diverge. Next fresh seed after this block: 20297200.

Primary descriptive statistic: per-seed paired difference in two-game mean spread, treatment minus control. With two clusters this is exploratory only; do not claim strength or calculate a confirmatory interval. Secondary measures: W/D/L; full/fallback trials; active/inactive decision counts; exact root ID and visit coverage; cap hits; all 16 worker job counts; Mitsake and Macondo CPU; full decision wall; total game thinking wall; trace integrity. Any integrity deviation invalidates the allocator comparison.

No tuning, threshold change, promotion, or default change follows from this screen. If integrity passes and the result justifies further work, estimate sample size on a separately specified confirmation and freeze the package before using fresh seeds.
