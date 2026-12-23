# M1344 closeout — native sibling lane cache activation

**Result: max-score cache branch did not activate in the ordinary depth-two decision path; performance gate failed.** On 12 registered public views, six roots × 4 depth-two trials per candidate completed under both arms, with exact action parity on 12/12. The cache reported 0 hits, 0 misses, and 0 entries on every root, confirming that this live path does not call the max-score generator being cached. Candidate and control therefore did not differ in useful work. Paired candidate/control wall ratio median was 1.120 (11.96% slower); seven roots were over 5% slower. Separate arm medians were 126.4 ms candidate and 129.9 ms control, but with no cache activation this timing is noise, not a gain.

The implementation remains opt-in and changes no default. Its exact max-score/count parity fixture passed. M1343's static lane opportunity does not establish reuse in production's actual reply generator. A distinct follow-up may target the observed best-play path, with fresh registration and an independent activation gate. No strength inference.

The same 12 public M1273/M1126 views were used; trace and source hashes are in `M1344_native_sibling_lane_cache_screen.json`.
