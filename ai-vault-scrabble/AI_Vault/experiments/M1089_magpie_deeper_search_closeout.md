# M1089 MAGPIE deeper-search exploratory panel closeout

**Complete coverage; integrity pass; exploratory only.** The frozen runner completed 80/80 legal games and 40/40 seat-swapped clusters on fresh seeds 20301761?20301800. Independent replay/search audit passed 1,995 public decision views with zero hidden-state fields, 1,006 legal MAGPIE decisions (868 native unseen-rack simulations; 138 finished exact calls), zero fallbacks/timeouts/forfeits, and all bilateral game clocks below 60s. Maximum side usage was 25.414s. All 80 startups were READY on their first attempt.

## Search escalation and outcome

Pinned seedless probes established activation before registration. On identical archived early/mid/late/exact views, 7-ply/1.2s and 3s exact produced 2.2?3.6x as many completed iterations (sample-dependent), one changed late move, and exact depth 6 vs 5 while completing legally. During games the candidate used 1,488.300s total vs champion 99.588s, a 14.945x charged wall ratio despite the common 60s cumulative per-side/game cap.

MAGPIE scored **24?0?56**, match-point rate **0.300**, paired cluster-bootstrap 95% CI **[0.200, 0.400]**, using the preregistered 20,000-resample bootstrap RNG seed 1089. Mean signed spread was **?77.625**, 95% CI **[?100.675, ?54.687]**. The interval remains below .5 against this champion on this host. Relative to M1088's distinct fresh block, the point estimate moved from .25 to .30 and spread from ?83.325 to ?77.625; those cross-block differences are descriptive, not a paired treatment effect. This does not show a strength win and does not support promotion.

## Summary metadata discrepancy

The unchanged frozen M1084 runner still carries M1088's static experiment label and bootstrap seed 1084. Its raw completed summary is preserved as `M1089_magpie_summary.json`. No games were rerun and no source/criteria were edited after invocation. The same frozen cluster records were reanalyzed with the prospectively registered seed 1089; corrected registered metrics and full independent audit are in `M1089_magpie_registered_summary.json` and `M1089_magpie_postrun_audit.json`. This resolves the analysis-seed mismatch while retaining the raw artifact.

The conclusion is limited to this tested profile and official CSW24-trained table used on NWL23; it does not establish performance of the strongest available MAGPIE profile. No defaults changed; M1038 remains held.

Artifacts: preregistration, `M1089_magpie_profile_preflight.json`, `.tools/M1089_magpie_seedless_profile.json`, progress JSONL, cluster progress JSONL, raw runner summary/log, registered summary, and post-run audit.
