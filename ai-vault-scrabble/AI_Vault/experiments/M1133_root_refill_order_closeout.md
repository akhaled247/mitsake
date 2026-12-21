# M1133 corrected root-refill order screen

**Decision: NO ADVANCE.** The corrected refill order often changed the selected root but did not improve held-out proxy utility enough to justify integration.

The outcome-blind frozen cohort contained 12 distinct M1126 clusters, four views per bag phase. Both modes used the same six static-equity roots, 16 discovery worlds, `max_score` replies, utility, and 32 held-out worlds per view. Opponent racks were sampled from each public unseen multiset and shared between arms. The corrected candidate drew our root refill before the simulated reply; the legacy arm preserved EX-017 semantics. Both selected actions were evaluated on holdout worlds using corrected order. All 576 sampled worlds passed public unseen/sample inventory checks, all roots came from legal move generation, and the focused draw-sequencing test passed (2 tests total including legacy-value parity).

Corrected timing changed **10/12** selected actions. Held-out mean utility delta was **-0.616 points**, hierarchical 95% bootstrap interval **[-3.035, +1.458]**. Phase means were early **-0.915**, middle **+1.308**, late **-2.242**. The p90 per-view wall ratio was **0.978**.

Registered gates passed: action changed in >=3 views; each phase changed; p90 wall ratio <=1.10; public inventory checks passed. Gates failed: mean held-out gain >=+2; interval lower bound >0; no phase below -2 (late was -2.242). Therefore **no production integration or strength claim**. The temporary helper branch and its focused test were removed; the current engine path and defaults are unchanged. The self-contained experiment runner retains the corrected trial implementation for reproduction; no official seeds were involved.

Artifacts: `M1133_root_refill_order_preregistration.md`, `M1133_frozen_fixtures.json`, `M1133_root_refill_order_screen.py`, `M1133_root_refill_order_progress.jsonl`, and `M1133_root_refill_order_results.json`.
