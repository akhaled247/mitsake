# M600 results: preserve union roots with balanced cap-fill

**Classification:** Integrity passed; compute mechanism passed; five-pair strength screen is descriptive only. No strength claim or default change.

## Integrity

Both arms completed all five fresh games on seeds 20270303–20270307 against pinned Macondo v0.13.9 SIMMING_BOT. All 53 frozen files matched, all EX-182 settings matched, both panels had zero truncations, and the logs had no helper, illegal-move, court, or runtime failures. Combined panel wall was 525.62s. The full test suite before freeze passed: 665 passed, 1 skipped; focused Python/Rust checks passed 76 tests.

## Registered mechanism measures

Treatment preserved the union candidate list and used balanced rounds until the 1200ms rollout cap. It completed 390.26 full depth-2 trials per decision versus 113.28 for control, a **3.445×** rate. Mean rollout time was 1251.31ms versus 1004.23ms, a **24.6%** increase. Median per-record root-visit range was 1 (maximum 1); actual visits equaled full plus fallback calls in every record. There were 60 treatment budget records and 59 one-call fallbacks on cap-hit records.

This passes all registered mechanism gates. Native call mean/max were 1199.78/1650.28ms for treatment and 958.39/2655.47ms for control. Maximum full-decision wall was 2529.83ms and 2676.94ms respectively; no total-decision deadline was configured. Exact endgame work was 2 solves/8,047 nodes/0.489s treatment and 3 solves/1,780 nodes/0.169s control. These realized compute differences are reported without filtering outcomes.

## Descriptive game outcomes

Both arms went 3–0–2. Control mean spread was +62.4 (panel 95% interval [-12.20,+137.00]); treatment was +44.0 ([-44.90,+132.90]). Paired treatment-minus-control spreads on seeds 20270303–20270307 were **+163, -89, -54, -183, +71**, mean **-18.4**. This five-pair screen has no strength inference; its registered obvious-harm rule did not trigger.

## Decision and continuation

The allocator achieves its intended utilization mechanism while retaining broad union roots, but this screen did not show a positive strength signal. Because the effect is mixed and the harmfulness stop did not trigger, proceed to an independently preregistered 20-pair EX-182 relative confirmation on fresh seeds 20270308–20270327. Require paired t 95% CI (df=19), mean >= +8, and lower endpoint >0 for comparative evidence. Keep the candidate opt-in and do not alter defaults or champion.

Artifacts: `M-600_implementation_freeze.json`, `M-600_integrity_audit.json`, `M-600_results.json`, raw panel JSON/JSONL/logs, preregistration, divergence memo, and the frozen seed-ledger snapshot.
