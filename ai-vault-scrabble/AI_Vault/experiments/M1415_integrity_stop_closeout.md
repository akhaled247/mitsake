# M1415 protocol amendment 01 / integrity stop — no outcome inference

Two integrity/disposition facts are recorded before any outcome analysis:

1. **Seed-row pre-invocation marker failed.** The command intended to change seed row `20303421-20303440` from `RESERVED_NOT_INVOKED` to `INVOKED_RETIRED` before launching the main arms ran from the repository root with a wrong relative Python path, so the marker did not write. The launch script then ran both 40-game arms on exactly seeds `20303421-20303440`. The row is now corrected to `INVOKED_RETIRED` (not `CONSUMED`) with this disclosure. No seed was reused or duplicated.
2. **Control arm clock audit failed.** The frozen outcome-excluding audit for `M1415_main_control` reported `decision clock limit/validity failure at game index 4` and `turn clock limit/validity failure at game index 4`. The offending event is a Macondo Zig `go auto` decision of **2,053.166 ms**, 3.166 ms above the preregistered 2,050 ms ceiling; that game's Mitsake maximum decision was 384.844 ms. The candidate arm passed its 40-game audit with zero errors.

The preregistered M1415 gate required both arms to pass the 2,050 ms clock audit. It failed, so no paired analysis, summary, result markdown, or outcome inference was produced. The preregistered cohort is closed; outcomes remain unanalyzed and the seed block stays `INVOKED_RETIRED`. This is a harness/timing-integrity stop, not evidence against the pre-endgame adjustment mechanism. A future independent test, if selected, must use fresh seeds and a prospectively registered clock policy; it may not reuse this block or reinterpret this run.

Preserved artifacts: smoke and main arm panels/progress/turns/stdout/stderr/exits, both main audit JSONs (`M1415_main_control_audit.json` `integrity_failed`, `M1415_main_candidate_audit.json` `integrity_pass`), source freeze, preregistration, and the fit script/result.
