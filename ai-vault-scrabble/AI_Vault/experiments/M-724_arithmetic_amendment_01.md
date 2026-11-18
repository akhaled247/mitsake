# M724 arithmetic amendment 01

**Recorded before any M724 seed-free fixture or target evaluation.**

The preregistration correctly specifies 192 treatment discovery calls, 192 control discovery calls, and 128 paired validation worlds evaluated for both selected actions (256 calls). Their sum is **640 calls/root**, not the previously stated 448. The stage schedule, equal discovery budgets, validation sample, primary metric, thresholds, seed policy, and all other criteria are unchanged. The preregistration and three-family slate now state the correct total. The initial helper test exposed this arithmetic inconsistency using only synthetic values; no root, native evaluator, fixture seed, or target seed was evaluated.

Before launching a full runtime probe, the focused helper test must verify exactly 640 calls. Freeze and later runtime artifacts must record this amended total.
