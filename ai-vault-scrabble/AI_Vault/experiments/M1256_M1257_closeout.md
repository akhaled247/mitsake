# M1256/M1257: 2 s native sampling screen and independent value check

M1256 compared native 6x4 against native 6x64 on the same 12 outcome-blind M1126 development positions (four each early/middle/late), four paired RNG seeds per position. Both used the same 2,000 ms decision cap, 20 ms reserve, four-worker environment, equity top-six roots, and score guard. Fixed M1254 native depth-2 values supplied the first independent reference.

- Mean reference-value delta, 6x64 minus 6x4: +0.977 points/view; position-bootstrap 95% CI [+0.305,+1.784].
- Control mean wall: 68.2 ms/decision. Candidate mean: 844.2 ms; p95 1,987.2 ms. Six of 48 candidate decisions reached at least 1,900 ms; four had at least one incomplete planned trial (mean 380.9 of 384 trials completed).

M1257 reevaluated the fixed M1256 choices on 32 new common racks per position, independent from both the M1254 reference and M1256 choice seeds. The estimate fell to +0.346 points/view, hierarchical position/world bootstrap 95% CI [-0.847,+1.535].

**NO DEVELOPMENT CONFIRMATION.** The candidate can spend substantially more time and the first reference favored it, but the independent check does not establish a value gain. Do not change champion defaults or claim stronger play from this screen. The next valid test is a preregistered, fresh-seed, seat-swapped 6x64-vs-6x4 Macondo panel at the same 2 s actor clock.

Artifacts: `M1256_clock_budget_root_sampling_screen.json`, `M1257_root_sampling_value_confirmation.json`; scripts `m1256_clock_budget_root_sampling_screen.py`, `m1257_root_sampling_value_confirmation.py`.
