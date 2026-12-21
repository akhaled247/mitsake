# M1154 immediate post-root bingo tiebreak closeout

**NO ADVANCE / GATES FAILED.** The candidate changed **1/12** roots. Held-out utility delta was **+0.286** with hierarchical 95% CI **[-0.135,+1.207]**; immediate bingo availability delta was **+0.0026** with CI **[-0.0052,+0.0156]**. The preregistered required deltas were +1.0 and +0.05, with both interval lower bounds >0. Early changed 0/6; middle changed 1/6. p90 selection-work ratio was **4.93x** against the 1.50x limit.

The native batched bingo predicate was exact on 384 sampled rack-board pairs and 3.87x faster than Python full move generation, but did not make this root policy selective or cheap enough. Retain it as an opt-in diagnostic primitive only; no engine policy/default change or strength claim. Do not retune M1154 views.

The cohort used 12 fresh M1126 game1 public views, six early and six middle, from distinct clusters, with 16 discovery and 32 held-out common worlds/view. Full per-view evidence and hashes are in `M1154_immediate_bingo_root_results.json`; preregistration, frozen fixtures, runner, and batch-predicate smoke are adjacent. Runtime: **46.68s**.

Next direction: leave the local one-turn bingo tie-break family. M1153's expected opportunity gap survives refill normalization, while M1154 found little root separation among near-equal choices. Test a materially longer horizon that can value cumulative board/rack trajectories, under a bounded local screen.
