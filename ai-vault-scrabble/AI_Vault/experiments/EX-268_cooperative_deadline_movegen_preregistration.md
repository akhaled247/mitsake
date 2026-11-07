# EX-268 preregistration - cooperative deadline-aware move generation

**Date:** 2026-11-04. **Survey:** [M-287](M-287_deadline_aware_movegen_survey.md). **Status:** fresh seeds registered before preregistration and implementation. **Promotion:** none; EX-182 remains the only formal court.

## Hypothesis

Adding cooperative deadline checks inside the native GADDAG root and reply traversals will make 6,000ms depth-2 decisions return a legal move within 100ms of the target on at least 99% of measured turns, while preserving the exact move set when the deadline is absent. Under a 6,000ms exploration cap, treatment will not be crushed relative to the unchanged non-cooperative implementation.

## Primary intervention

Add an optional absolute native deadline to move-generation traversal. On expiry, unwind immediately while retaining the best legal placements already recorded. Root search may choose from the legal partial root set; a depth-2 reply traversal that expires marks its trial incomplete and uses the existing fallback. Check only at amortized recursive checkpoints. Unbounded APIs and default behavior remain unchanged. Enable the cooperative deadline only in the treatment.

Both arms use Rust against NWL23 `macondo-simming`, depth 2, 12 candidates, 64 configured trials, `equity_score_union`, 6,000ms total decision deadline, spread objective, max-score replies, legacy transition and utility, uniform rack model/allocation, exact endgame threshold 6, and the score-sacrifice guard. Treatment and control use their separately registered fresh seed blocks at the same configured and intended actual compute budget.

## Registered panels and gates

| Panel | Seeds | Rule |
|---|---|---|
| Treatment screen | 20265731-20265735 | Replacement screen; the first registered block 20265676-20265680 was retired after a startup failure before game setup under the preregistered any-start consumption rule; max 2h |
| Control screen | 20265681-20265685 | Run serially; max 2h |
| Treatment exploration confirm | 20265686-20265705 | Only if both screens complete, neither is crushed, treatment correctness passes, and deadline gate passes |
| Control exploration confirm | 20265706-20265725 | Pair with treatment under combined 4h cap |
| Hasty guardrail | 20265726-20265730 | Conditional non-collapse diagnostic only after eligible treatment evidence |

The deadline gate is measured from `SearchAgent.choose()` entry through return of the move. Treatment must have zero illegal or missing returned moves, zero transition/tile-conservation violations, and no more than 1% of decisions with overrun greater than 100ms; the 99th percentile must be at most 6,100ms. The no-deadline Rust/Python movegen parity test must prove exact result parity. Stop a treatment screen for any correctness failure, any 5-game mean <= -40, score rate <= .15, or deadline-gate failure. A screen never clears a rung.

Control deadline misses are reported as a control defect and make any strength comparison compute-mismatched; do not promote or claim a matched-compute advantage in that case. If both arms pass the deadline gate, report treatment-minus-control mean and approximate 95% interval. Report per-arm actual end-to-end compute, search compute, deadline-overrun distribution, movegen truncation count, trials completed/fallback, cap hits, full game spreads, and replay divergence. Replays are diagnostic only.

## Quality gates

Before implementation, record the existing full pytest result as the pre-change floor. Add focused native tests for deadline expiry inside root and reply traversal, legal partial results, bounded cancellation latency, unchanged no-deadline movegen, and deterministic fallback. Verify Rust/Python parity where applicable, build the release extension, run native/focused tests, and run the full post-change project quality suite before panels. Preserve every project quality floor. Run panels and replays serially; do not overlap them with pytest.

The conditional confirm and guardrail blocks are retired unused if the screen or correctness gates fail. This is exploration only. No champion default changes and no rung advancement follow from EX-268; formal promotion remains the frozen EX-182 court with its existing significant-win rule.

## Pre-panel implementation amendment (2026-11-04)

Before collecting EX-268 data, code inspection showed that the existing total-decision-deadline switch would also enable
cooperative movegen in the control arm. The implementation now has a separate opt-in
`--search-cooperative-movegen-deadline` switch. Pass it only to the treatment; both arms retain the same
`--search-total-decision-deadline-ms 6000` budget. This separates the intended primary intervention from the shared
deadline and preserves the preregistered matched-control comparison. The root and reply traversals use the same
cooperative traversal mechanism; no other search or evaluation behavior changes.

The first treatment panel command failed before game setup because the Python wrapper used the wrong keyword when
constructing the agent. It produced no panel JSON or game result. The attempted treatment block `20265676-20265680` is
retired as consumed under the registered any-start rule. The replacement screen block `20265731-20265735` was registered
before retrying the panel; all other conditional blocks remain unchanged.
