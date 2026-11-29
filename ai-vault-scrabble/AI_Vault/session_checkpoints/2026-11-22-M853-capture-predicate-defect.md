# M853 checkpoint: capture predicate defect

- Capture used the full reserved local seed block 8530101-8530132, producing zero roots; no rollout ran.
- Parent elapsed 126.9s, no timeout. Local NWL23 only; no Macondo/official seeds/cloud.
- Implementation bug: tested `game.turn >= 4`, but that field is player ID 0/1; intended predicate is ply index >=4.
- Classify as implementation/capture defect, not a research falsification or cohort-feasibility result. Retire the full frame; do not retry it.
- Correctness repair may continue in the same Search family only with an explicit recorded exception, a fresh reservation, and unchanged M853 mechanism/gates.
- No strength or production-default claim. M794 remains the latest valid competitive result.
