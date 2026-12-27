# M1477 closeout: strict score-gain guard development diagnostic

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL PANEL.**

The strict score-gain guard was tested on 40 fresh local Greedy-prefix public
views (local seeds 914798101-914798140), eight paired native depth-1 choice
replicates per view, and 32 independent shared-world depth2 reference values.
It changed 35/320 decisions (10.94%): equal-score, lower-static-equity rollout
overrides were restored to the equity-six top play. Mean held-out reference
value (strict minus current) was +0.0993 points/decision, but the
view-cluster bootstrap 95% CI [-0.0974, +0.317] crossed zero. The
preregistered advancement requirement (positive mean and CI lower >0) failed.

All 40 views completed, current-guard parity matched, all moves were in the
legal six-root support, all 24 configured trials per decision completed, and
maximum decision wall was 321.94 ms. No official seeds were reserved or
consumed; no engine or default change is authorized. This route is closed on
its local views without retuning.

Artifacts: `M1477_strict_score_gain_guard_preregistration.md`,
`M1477_development_diagnostic.json`, and
`mitsake/scripts/m1477_strict_score_gain_guard_diagnostic.py`.
