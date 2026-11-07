# EX-269 preregistration — soft search limit with hard return deadline

**Date:** 2026-11-04. **Survey:** [M-290](M-290_soft_hard_deadline_reserve_survey.md). **Seeds registered before preregistration and code.** **Promotion:** none; the EX-182 court remains frozen.

## Hypothesis

Keeping EX-268's cooperative GADDAG cancellation while reserving 250ms inside the 6,000ms decision deadline for trial unwinding and legal move return will satisfy the treatment deadline gate on the registered five-game screen, with no correctness failures. The reserve may reduce search strength slightly; actual search and end-to-end compute will be reported separately.

## Primary intervention

Add one explicit `search_decision_deadline_reserve_ms=250` treatment setting. Under an outer `total_decision_deadline_ms=6000`, SearchAgent gives native depth-2 search at most 5,750ms. EX-268's cooperative root and reply GADDAG traversal remains enabled. When the internal cap expires, root movegen returns its accumulated legal partial list or existing fallback; reply work unwinds to the legal root. The outer decision remains capped at 6,000ms. The control retains the cooperative traversal but uses the full 6,000ms internal search cap with no reserve.

Both arms use Rust, NWL23 `macondo-simming`, depth 2, 12 candidates, 64 configured trials, `equity_score_union`, max-score replies, legacy transition and utility, uniform rack model and allocation, spread objective, exact endgame threshold 6, and the score-sacrifice guard. Both have the same 6,000ms end-to-end decision budget. The internal search budgets differ by the intervention, so compare strength together with the explicit compute-for-strength tradeoff; do not describe the arms as equal search compute.

## Registered panels and gates

| Panel | Seeds | Rule |
|---|---|---|
| Treatment screen | 20265736-20265740 | Run first; max 2h |
| Cooperative no-reserve control screen | 20265741-20265745 | Run serially; max 2h |
| Treatment exploration confirm | 20265746-20265765 | Conditional on complete screens, treatment correctness/deadline pass, and no crushed treatment screen |
| Cooperative no-reserve control confirm | 20265766-20265785 | Pair with treatment only if eligible; combined cap 4h |
| Hasty guardrail | 20265786-20265790 | Conditional non-collapse diagnostic after eligible treatment evidence |

Treatment correctness requires zero illegal or missing returned moves and zero transition/tile-conservation failures. The deadline gate is measured from `SearchAgent.choose()` entry through return: no more than 1% of decisions may exceed 100ms over the 6,000ms total deadline, and p99 must be at most 6,100ms. The focused native tests must exercise reserved-cap application, partial legal roots, reply fallback, and unchanged behavior when reserve is zero. Preserve exact unbounded Rust/Python movegen parity.

Stop the treatment screen for a correctness or deadline-gate failure, mean spread <= -40, or score rate <= .15. A five-game screen never clears a rung. The control's deadline misses are reported; if they occur, any treatment-control strength estimate is compute-mismatched. If the treatment passes, report treatment-minus-control spread and interval plus both arms' actual end-to-end and search compute, cap hits, movegen interruptions, trials/fallbacks, overrun distribution, per-game spreads, and replay divergence.

Replays are diagnostic and must mirror the reserve and cooperative flags exactly. Promotion remains frozen on EX-182; no EX-269 result can clear rung 13. If any run cap prevents completion, record it as incomplete and do not infer strength. The registered conditional blocks are retired unused when treatment fails a gate.
