# Session 258 - M547 fresh cohort

M546's 3s Macondo history collection failed after four terminal games with `endGameBest` timeout panic. The ten-seed block 20269708-20269717 was retired without partial analysis.

M547 preregistered a single change, Macondo decision allowance 3s->6s, on new seeds 20269718-20269727. All ten games completed in 764.2s. Exact replay passed 227 turns and all terminal states; zero truncations/helper failures/Mitsake overruns. Frozen inputs match. This is cohort collection only, not strength. Seeds spent; next seed 20269728.

Next M548: apply M545's unchanged first-eligible-per-game state selector and context-bound RangeFinder inference protocol to these 10 games; selection/inference freeze before scoring. Registered gate >=8 states with exact parity/inference, no process timeouts, and positive true-leave LiftBits >=70%. No production/default/champion changes.
