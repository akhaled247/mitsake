# M865 feasibility results: QD support-regret roots

**Disposition: source-feasibility gate failed.** The registered QD mechanism, pilot regret, root snapshots, and exact oracle were not evaluated.

- Frozen v01 checksum audit passed for all 13 preregistered inputs.
- Focused tests: 4 passed in 1.302 seconds.
- Feasibility runner scanned all 264 registered local seeds, 8651001-8651264, in 582.832 seconds (900-second cap).
- 24 seeds produced one eligible root each. Eligible descriptor coverage was 3 cells in the even partition and 4 in the odd partition, with 3 shared cells. The frozen gate required 16 shared cells.
- Runner status: `FRAME_EXHAUSTED`. The durable output records `root_states_saved=false` and `values_computed=false`.
- No M865 source-frame seed was invoked; no root value, support regret, or strength outcome was computed.

This establishes that the exact M740 eligibility/descriptor combination has poor coverage under this Greedy-vs-Greedy local source frame. It does not falsify MAP-Elites or the general possibility of root-support counterexamples. Do not relax eligibility, widen the frame, or calculate values on this cohort under M865. M740/M819/M821/M830 roots and data remain excluded.

Reproduction command, frozen inputs, focused-test result, per-seed event journal, aggregate JSON, and SHA-256 hashes are recorded in `M-865_feasibility_source_freeze_v01.md`, `children/M-865/feasibility_events.jsonl`, and `children/M-865/feasibility_result.json`. The QD source/pilot/oracle stage is closed unless a newly preregistered approach changes how representative roots are obtained without changing these frozen thresholds after inspection.

## Post-run design correction (2026-11-22)

The preceding source-coverage interpretation is superseded. A mathematical audit found the frozen >=16 common-cell gate impossible: tile conservation fixes board occupancy at 84/85 for eligible bag counts, making the occupancy descriptor constant; with bag 1 there are at most 8 hidden rack/bag partitions, making its world-count bin constant; with bag 2 there are at most 36. Across the two bag strata and three play-count bins, no more than 9 descriptor cells can exist. The observed 3 common cells remain valid descriptive counts, but they do not demonstrate narrow source coverage or a QD limitation. M865 is a protocol/design failure and did not test QD. See M-865_postrun_descriptor_bound_audit.md; do not replay or amend the frozen gate.
