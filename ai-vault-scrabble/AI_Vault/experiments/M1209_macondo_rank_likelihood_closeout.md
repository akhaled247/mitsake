# M1209 Macondo rank-likelihood diagnostic closeout

**Status: NOT MEASURED / INPUT INSUFFICIENT.** M1099 turn records deliberately retain public search views but omit Macondo's own rack and move-choice view (`agent_id=macondo-elite` records have no `public_view_before`). The preregistered rank likelihood requires the opponent's own rack and legal action set to evaluate its move rank. No likelihood, result, or inference was computed; the filter's all-cluster guard stopped the runner. No M1099 outcome field was used.

The M1099 data remain valid for public phase and loss localization. They cannot support this move-rank calibration without exposing Macondo's private decision view. A separate diagnostic on M1126's actor-only Quackle decision views is registered as M1210; it will be labeled as Quackle policy behavior, not Macondo behavior.

Evidence: `M1209_macondo_rank_likelihood_preregistration.md`, `mitsake/scripts/m1209_macondo_rank_likelihood_screen.py`, and M1099 trace `M1099_turn_progress.jsonl`.
