# M1452 protocol amendment 01: clock overrun attribution only

The registered smoke seed 20303690 reached the selected root and exited before writing a smoke artifact because at least one root decision exceeded 2,050 ms. No terminal game outcome was generated or analyzed. The original smoke gate failed; the reserved M1452 main block is retired and cannot be invoked under M1452.

Use one additional fresh diagnostic seed, 20303703, with the unchanged policies and clocks. Record control depth1 and candidate depth2 root elapsed times in a smoke-only artifact; do not inspect move quality or continue either game. This diagnostic exists only to identify which call exceeded the ceiling. A pass cannot reinstate the failed original smoke gate or authorize M1452 main. No threshold, endpoint, or adoption criterion changes.
