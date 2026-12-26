# M1438 result: bag-zero opponent rackout prevalence and rescue coverage

**Outcome-blind screen complete. The numerical gate passed, but no distinct rescue mechanism was established; no engine integration.**

On 160 hash-selected public bag-zero roots from 160 M1372 pairing clusters, the logged production action gave the opponent a legal immediate full-rack win in 40 cases (25.0%). All 40 had at most 14 combined rack tiles. The exact root solver completed 10/40 threat roots (25%); a separate fixed-action check proved two non-loss alternatives. Both were immediate self-rackout wins, requiring zero search nodes. The rescues split as 0/8 for roots with <=6 total rack tiles and 2/32 for roots with 7–14. Thus the preregistered counts passed, but both recovered cases duplicate the direct winning self-rackout mechanism already tested in M1420. No nonterminal win or draw rescue was found. The specific new opponent-threat route is not justified for integration from this evidence.

Mean exact threat-detection time was 3.43 ms/root on the existing local native build; this is diagnostic overhead, not a game-clock strength result. No game outcomes, hidden racks, new game seeds, match seeds, or shared engine sources were used. The initial runner stopped on a terminal-score replay check; amendment 01 corrected the check to include WESPA-double settlement, retained the failed logs, then passed the excluded smoke and completed the frozen cohort. The rule and thresholds did not change.

Artifacts: `M1438_bagzero_opponent_rackout_preregistration.md`, `M1438_source_freeze_v2.json`, `M1438_smoke_v2.json`, `M1438_results_v2.json`, the M1438 v2 stdout/stderr logs, and retained failed-preflight logs. The unique diagnostic runner is `mitsake/scripts/m1438_bagzero_opponent_rackout_screen.py`.
