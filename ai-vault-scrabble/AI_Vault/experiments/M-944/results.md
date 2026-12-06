# M944 production-path bagless terminal diagnostic

## Result

On 34 fresh reachable NWL23 Greedy-self-play bagless positions with an immediate outplay, the corrected terminal branch changed the selected legal move in **55.9%** of states (19/34). Control selected an immediate outplay in **14.7%** of states; treatment did so in **70.6%**.

The paired seed-cluster change in outplay-choice rate was **55.9%** (95% t interval [38.3%, 73.5%], 34 seed clusters). This interval describes the selected Greedy-self-play stratum only; it is not a match win-rate or competitive-strength estimate.

## Correctness gates

Both terminal modes were evaluated by the same frozen binary and same production legacy `depth2_trial_value` implementation, with only the terminal early return toggled. State/move support integrity passed across **25,614** actions. Treatment returned the exact terminal oracle value on **118/118** outplay actions. The toggle left **25496/25,496** non-outplay values unchanged.

This is a concrete position-level diagnosis: continuing the root outplay into opponent reply generation often undervalues the terminal move enough to change the preferred action in these reachable states. The synthetic fixture also verified a selected-move flip with a direct terminal oracle.

## Runtime and limits

The paired native evaluation work took 14.95s with the correction disabled and 15.01s enabled (ratio **1.0044**). This is batched diagnostic time across the cohort, not production decision latency, complete-game thinking time, or total-game efficiency.

No champion/default change is authorized. Competitive strength and per-game time remain unmeasured; a fresh matched-game comparison is required before promotion. Raw position-derived action/value records, frozen source, and analysis input lock are preserved here.
