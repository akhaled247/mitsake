# M-351: Opponent-model consistency corpus audit — results

## Disposition

No eligible disjoint archived cohort was found. The only trace set in the vault with the next-turn Mitsake rack observations needed to reconstruct public rack uncertainty is M-310, already used by M-313/M-314 and this M-350 descriptive audit. Later EX-279–282 Macondo game logs record public board/action/score/rack-size fields, but not the acting Mitsake tile identities. M-333–335 are local search-state traces without observed Macondo choices. M-301 replacement-test artifacts remain sealed and were not inspected.

The corpus screen used filename/field-schema inspection only; no model was fitted or evaluated and no seed was spent. The offline disjoint-cohort test is blocked by missing observations, not by evidence against the model-consistency hypothesis. Do not substitute the reused M-310 rows or unseal M-301.

## Next experiment

Collect a fresh 20-game observational cohort under the already used M-310 live-reply court. Record only the Mitsake acting seat's rack on its own turns, as the existing `ex043_macondo_panel.py --include-search-rack-in-turns` option does; never record Macondo racks, bag order, or hidden particles. Register a dedicated fresh seed block and preregister before collection. Use fixed game-level train/evaluation groups for an offline response-model consistency screen; keep any later strength trial on separate fresh seeds and matched compute.
