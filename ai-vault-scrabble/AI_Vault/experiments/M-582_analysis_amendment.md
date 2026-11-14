# M582 analysis amendment

The frozen M582 runner's summary flag `every_prior_fallback_recovers_static_top` compared every M581 baseline fallback state to the M582 output. That is not the preregistered trigger condition: M582 requires exact static-top output **when the recovery code fires**. The implementation records `root_legal_moves_stat=len(legal_plays)` only when it regenerates the root set. Use that field to identify actual recovery events; the M581 event is not assumed to repeat on a separate timed call.

On the frozen M582 output:

- Recovery fired in 2 states; both selected the exact independently ranked static-equity top play.
- The third M581 baseline fallback did not recur; native returned a play, so the recovery path did not fire.
- All five states without a baseline fallback retained their prior treatment action exactly.
- All 8 control calls matched M581, all 16 measured actions were legal, no treatment returned exchange/pass with legal plays, and maximum decision time was 576.078 ms against the 6,000 ms cap.

Applying the preregistered conditions with actual recovery triggers, the opt-in recovery screen passes. The original frozen JSON and runner remain unchanged; their aggregate `quality_gate_passed=false` reflects the runner's overly broad comparison described above. This correction changes no metric threshold or observation.

