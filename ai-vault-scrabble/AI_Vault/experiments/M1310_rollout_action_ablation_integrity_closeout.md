# M1310 rollout-action ablation integrity closeout

**Disposition: INTEGRITY STOP / NO STRENGTH INFERENCE.** Both 16-game arms completed on the registered eight paired clusters. The rollout arm passed outcome-excluding legality, deal, configuration, and 2,050 ms decision-clock audit. The forced-static arm failed the clock audit on three SearchAgent decisions: game indices 3, 5, and 8 took 2,202.798, 2,300.583, and 2,311.729 ms. No official W/D/L or spread outcomes were inspected or analyzed. Seeds 20302936-20302943 remain `INVOKED_RETIRED`.

**Cause.** `SearchAgent._rust_rollout_eligible()` excludes any non-`None` `equity_lead_floor`. The static ablation therefore left the native Rust chooser and used the slower Python depth-one loop; the control stayed native. This violated the intended matched execution path and the registered clock gate. The static-arm audit JSON records only these integrity errors and explicitly excludes outcomes.

The controller's first audit invocation also used a relative script path and returned before creating an audit file. The same independent audit was then run from `mitsake/`: control passed; static failed as above. No results analysis ran. Evidence: both panel/turn/progress streams, both audit files, `M1310_controller_status.json`, and the frozen inputs.

**Engineering response.** Carry the existing lead-floor threshold into the native depth-one chooser and retain the Rust path. This is a correctness/performance fix to the opt-in floor path; evaluate it with fresh inputs and a new seed block. M1310 remains invalid for competitive inference.
