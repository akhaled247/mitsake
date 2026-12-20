# M1224 equal-clock decision screen closeout

**Disposition: STOP before the 12-position screen.** The smoke actions were legal and repeatable, the root set matched at 12, and all treatment flags were active. However, the registered smoke wall guard failed: the serial control hit its cap after 555 complete trials while treatment completed all 768 trials in 4.153s. At least one of the four repeated end-to-end calls exceeded the preregistered 6.25s ceiling. No 12-position held-out regret values were evaluated.

This is evidence of a large throughput difference on one smoke fixture, not evidence that treatment chose a better action. M1224 is closed without changing its timing or quality criteria. No defaults or external strength claims. M1225 prospectively evaluates the same package with the already-tested M1042 whole-decision deadline origin and 15ms finalization reserve applied to both arms; it uses a new seed block.

Evidence: `M1224_smoke_12240001.json`; runner `mitsake/scripts/m1224_clocked_crn_parallel_decision_screen.py`.
