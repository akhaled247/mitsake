# Pinned Macondo horizon-leave source verification

Inspected 2026-12-03 America/Chicago while M933 remained frozen and running, without outcome inspection or protocol changes.

Source: https://github.com/domino14/macondo/blob/v0.13.9/montecarlo/montecarlo.go#L1075
Raw source SHA256: `124a681939f372754d01b0525cae3aeaed2f73be14272e5be0898619dfd55b54`. Downloaded for inspection under /tmp only; no external implementation copied into Mitsake.

In runIteration, the last two simulated plies provide leave corrections. The code obtains the value from the selected move's Leave(), adds it for the initial player and subtracts it for the opponent (lines1075-1086 in the inspected pinned file). addEquityStat combines simulation spread change with that leftover adjustment (lines183-187). Although Game has already played/refilled the move when this is computed, the move object retains the pre-refill leave. This directly supports valuing retained tiles rather than reading the player's refilled rack.

M931's correction captures the opponent's retained leave before refilling and uses it at the final own-action horizon. It does not port Macondo's implementation or establish equivalence of the engines: Mitsake's legacy draw order, short horizon, reply policy, terminal handling and sampled-world selector differ. M932 shows exercised candidate-value changes and default-path parity, not strength. M933 is the separate fresh strength/time screen. This source audit cannot change its gates or unlock outcome analysis early.
