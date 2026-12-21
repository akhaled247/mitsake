# M1151 deficit onset by phase

**Routing result: prioritize early/middle play.** On 36 M1126 depth-2 losses, the mean Mitsake lead moved from **-17.2** at the first early view (bag>=45; cluster-bootstrap 95% CI [-25.5,-10.2]) to **-70.7** at the first middle view (bag 20-44; CI [-91.5,-52.7]). Late and endgame means were -74.4 and -76.0. At the first middle view, **32/36 losses (88.9%)** were already nonpositive; **26/36** never recorded a positive lead. Only 5/36 were ahead at bag<=7 in corrected M1149.

The first transition from a positive lead to a nonpositive lead occurred in four losses during early play, three in middle play, two late, and one in endgame; 26 losses never led. This is descriptive, not action-level causality. It points the next study toward early/midgame scoring and rack quality rather than late conversion.

Score-vector interpretation was checked on **1,839** nonterminal consecutive decisions: every next actor view rotated `[actor, opponent]` scores and applied the prior move score with **zero mismatches**. One non-preregistered derived union field in the initial JSON double-counted overlap; the corrected per-game union is **32/36**, documented in `M1151_summary_integrity_note.md` and `M1151_corrected_routing_summary.json`. Phase means, intervals and per-game rows remain valid.

Artifacts: `M1151_deficit_onset_preregistration.md`, diagnostic, frozen trajectories, raw results and summary correction. No engine source/default/seed changed.
