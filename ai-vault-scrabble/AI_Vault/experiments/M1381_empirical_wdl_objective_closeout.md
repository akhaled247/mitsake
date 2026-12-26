# M1381 closeout — empirical-WDL objective failed activation

## Result

The preregistered 24-root outcome-blind pilot completed on four balanced public-state strata. The existing depth-2 `empirical_win_prob` and `spread` objectives chose the same root move on 24/24 states. Its registered minimum was four objective-driven action changes, so M1381 stopped before drawing hidden worlds or opening terminal outcomes. There is no WDL or strength inference for this objective.

Both depth-2 arms stayed well inside the 1.8s per-decision cap: empirical-WDL p95/max 348.5/484.4ms; spread 328.9/599.0ms. The current depth-1 reference differed from depth-2 spread on 9/24 roots (descriptive only; no registered terminal gate), which supports a separate depth-completion comparison on disjoint roots. M1275's earlier 12-view proxy comparison was negative and remains relevant prior evidence; M1382 must use fresh terminal worlds before deciding whether depth-2 helps.

Activation smoke completed all three policies legally on a disjoint public root. Depth-2 spread and empirical-WDL selected the same move there too. The first smoke attempt failed before any action search because the adapter unpacked Move objects as tuples; that attempt and its retired RNG label are retained in Amendment 01.

## Integrity

M1381 root cohorts were selected using only public fields, grouped by source seed, and balanced across bag and score-margin strata. No M1372 final outcomes were used in selection. The result writes only public-root/action hashes and timing. The first initial telemetry row exposed in the OpenCode breach came from cluster 20303149; that entire cluster was excluded from M1381.

The OpenCode launcher mistakenly wrote the brief path string into `brief.txt`, and a shared server ignored the intended permission override. The manager session read repository files and one M1372 turn record containing an actual rack/board, contrary to the cleared-brief rule. It was immediately interrupted; no further OpenCode calls used that session. `luna-opencode.ps1` is now corrected to read the cleared brief locally, pass its text inline, use a private standalone server, and apply v2 deny-all tool permissions. `opencode debug agents --standalone` confirmed the effective wildcard deny on the build agent. No local NWL23 lexicon or KLV contents were sent.

## Artifacts

`M1381_cycle_assignment.md`, `M1381_empirical_wdl_objective_preregistration.md`, `M1381_source_freeze.json`, `M1381_smoke.json`, `M1381_pilot_actions_locked.json`, `M1381_pilot.json`, `mitsake/scripts/m1381_empirical_wdl_objective.py`, and `luna-opencode.ps1`.
