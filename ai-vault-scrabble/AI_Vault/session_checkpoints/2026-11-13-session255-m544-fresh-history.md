# Session 255 - M544 fresh history cohort

M539-M541: corrected history-aware posterior showed opened-state signal but context/feasibility concerns. M542 block 20269698-20269702 retired after unfrozen partial collection and helper exit; M543 five direct calls on fixed CGP succeeded.

M544 collected five fresh games on seeds 20269703-20269707 using frozen M530 EX-182/3s settings. Strict same-process freeze verification passed; collection completed in 234.3s. All five games terminal; 120 turn rows exact replay; zero truncations, deadline overruns, helper failures. Integrity audit passes. This is a history-discovery cohort only; incidental five-game score has no strength interpretation. Seeds spent; next fresh seed 20269708.

Next M545: preregister and freeze selector choosing first eligible state per game, using the M539 criteria (at least five prior search plays, bag >=25, prior search play 1-6 tiles, current row opponent-to-move). Freeze GCG geometry/fixture and inference runner; parity preflight exact. Use context-bound Macondo helper budget10/cap3s for one call per eligible state, record true-leave LiftBits and clock. Keep all results exploratory; no promotion/default changes.
