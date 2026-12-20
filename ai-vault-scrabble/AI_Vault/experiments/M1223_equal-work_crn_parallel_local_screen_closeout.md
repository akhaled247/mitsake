# M1223 equal-work paired sampling plus parallel movegen closeout

**Disposition: STOP before the 12-position screen.** The registered equal-work question could not pass its smoke integrity gate. No held-out regret values or multi-position outcomes were evaluated.

On fresh smoke fixture `12230001`, both repeated actions were legal and stable, root sets matched at 20 candidates, and the paired, partial-rack, and parallel flags activated. With a 6000ms decision cap, both arms hit the cap: control completed 410 full depth-2 trials; treatment completed 1,080. The expected complete work was 1,280 trials per arm. End-to-end treatment wall was 6.140s. The candidate generated substantially more completed work under the same budget, but this is one smoke fixture and is not evidence of decision quality.

The fixed-work profile did not fit the fixture's 20-root union and clock. Temporary eligibility changes are reverted. No source/default change or strength claim is retained. The next distinct question, preregistered as M1224, is whether the extra completed work improves held-out decisions at a shared 6000ms wall budget. M1223's smoke seed is retired and excluded.

Evidence: `M1223_smoke_12230001.json`; runner `mitsake/scripts/m1223_equal_work_crn_parallel_local_screen.py`.
