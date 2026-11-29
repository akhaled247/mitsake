# Checkpoint: M819 root candidate support audit

M818 independently retested the four-worker bagless PVS runtime on eight fresh legal bag-empty 7-10-rack-tile states. All actions matched serial and were legal. Median wall ratio was 0.9926 (failed <=0.75); geometric CPU ratio was 1.0224 (within <=1.35, no aggregate CPU reduction). Close four-worker PVS as an efficiency no-go at these settings; keep it default-off. See `experiments/M-818_disposition.md` and `external_runs/M818/`.

M819 then audited the eight M816 cached decisions. Six Macondo SIMMING reference actions were in the existing equity-score-union top-12 support. The other two were outside top 12 and matched the two bagless treatment disagreements. Both appeared when the union width increased to 24 (reference ranks 15 and 25 in those width-24 ranked pools). Of the remaining six, the Macondo action was already supported, yet two still disagreed, so search evaluation remains a distinct gap. This is descriptive post-hoc evidence only; Macondo is not an exact oracle. No Macondo helper call, seed, match, or production change. See M819 disposition and artifact manifest.

## Active route

Next preregister M820: fresh local bagless positions, fixed 12-vs-24 root-candidate arms, same 6,000ms cap, legal move/tile checks and pinned local Macondo SIMMING action references. Record wall/CPU/depth/fallback as well as agreement. If the expanded candidate support does not improve the registered diagnostic enough to justify its screening cost, close this candidate-count route and choose a different integration gap. Do not tune on M816/M819. Keep licensed data local; official seed 20297485 remains unreserved. M794 is still the latest valid full competitive screen and did not advance. Champion/defaults unchanged.
