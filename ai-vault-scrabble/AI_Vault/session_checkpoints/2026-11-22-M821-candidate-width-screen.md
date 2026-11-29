# Checkpoint: M821 candidate-width diagnostic

M821 repaired the bagless config guard to allow widths 12 or 24 only in the existing opt-in route (default remains 12), rebuilt the release extension, passed the focused Rust parity/interruption test and all nine focused Python tests, and passed a zero-search preflight.

The fresh local cohort contained eight bag-empty 7-10-rack-tile states (seeds 8210101, 8210103-8210109). Width12 matched local pinned Macondo SIMMING choices on 6/8; width24 matched 7/8. All 24 Mitsake/Macondo actions were legal with tile invariants preserved; 0 fallbacks in either arm. Median completed depth was six in both arms. The registered directional diagnostic passes by exactly +1 reference agreement. Median wall ratio was 1.000; geometric CPU ratio 1.256, including one 93ms-to-603ms pair. This is a small local signal, not strength evidence. See `experiments/M-821_disposition.md` and `external_runs/M821/`.

M820 is closed as a guard/configuration stop before any search; local seeds 8200101-8200109 are retired. Its captured states were not reused in M821.

## Active route

M822 should preregister a default-off conservation-aware greedy leaf for bagless horizon search. Pinned Macondo v0.13.9's endgame solver uses a bounded negamax with greedy playout; at leaves it adjusts root-player continuation scores when the opponent holds tiles that cannot legally be played, while Mitsake currently uses immediate-score greedy completion. Reimplement the concept without copying GPL source. Test conservation/stuck-fraction correctness on deterministic fixtures, then compare to the fixed width24 baseline on fresh local states with the same 6,000ms cap, tracking Macondo reference alignment, CPU, wall, depth and fallback. This is diagnostic only. Do not use M816/M819/M821 states as M822 outcomes.

Do not launch a full competitive panel on this host: M796's suspend restriction remains. Current AC automatic sleep is set to Never, but explicit power-button sleep remains configured and prior Modern Standby events followed button presses. Colab remains barred for NWL23 pending the M815 rights scope. M794 is still latest valid full competitive result and missed advancement. Champion/defaults unchanged.
