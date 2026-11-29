# M865 post-run audit: the 16-cell feasibility gate was impossible

**Classification correction:** M865's recorded counts are valid, but its 16-common-cell feasibility gate could not pass under the frozen eligibility and descriptor definitions. The result must not be interpreted as evidence that the source frame sampled too few cells or that QD needs more roots.

## Proof from tile conservation

For every eligible root, both racks contain 7 tiles and the bag contains 1 or 2. The standard game has 100 tiles and `Game.assert_tile_invariant` requires all tiles to be on board, racks, or bag. Therefore board occupancy is fixed at `100 - 7 - 7 - bag_count`: 85 when the bag has 1 tile and 84 when it has 2. The registered occupancy threshold (`<=35` vs `>35`) is always `>35`.

The unseen support contains the opponent's 7-tile rack plus the bag. With bag count 1 there are 8 physical unseen tiles, so at most `C(8,7)=8` physical rack/bag partitions exist. The registered distinct-world count cannot exceed 8, so its bin is always `2-8`. With bag count 2 there are 9 physical unseen tiles and at most `C(9,7)=36` partitions, so either world-count bin may occur. Legal-play branching has three bins.

Thus at most `1*1*3 = 3` descriptor cells are possible in the bag-1 stratum, and at most `1*2*3 = 6` in bag-2: **nine possible cells total**, not 24. The preregistered requirement of 16 common cells was mathematically unattainable even with unlimited games. M740 used the same descriptor structure and a >=16-cell rule, so that historical threshold is likewise infeasible; M740's one-seed fixture failure remains a separate fact.

## Consequence

Keep the raw M865 count (3 common cells) but supersede its prior interpretation as a low-coverage/source-distribution result. M865 did not test QD or source coverage at a pass-capable gate; the frame's observed 3 cells are descriptive only. Its status is a **protocol/design failure**, not an algorithm result. The frame and labels remain retired; do not extend/replay or relax its registered rule after outcomes.

M867 used the same descriptor but a different preregistered gate (at least 4 treatment common cells and +2 vs control), which is below the feasible maximum of 9. M867's fresh paired result is therefore still adjudicated against its own attainable gate; it does not inherit M865 data.

Before any future descriptor-based registration, compute and record invariant-implied descriptor support and prove the primary coverage threshold is attainable. A future experiment may define a new descriptor and gate before collecting new data; it may not retrofit M865/M740 criteria.
