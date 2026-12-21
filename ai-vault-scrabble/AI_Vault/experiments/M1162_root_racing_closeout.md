# M1162: equal-call sequential halving for root search

**Status:** NO ADVANCE / NO ENGINE CHANGE.

Twelve public decisions (six early, six middle; 12 distinct M1126 control-arm clusters) compared fixed equal root sampling with sequential halving. Both arms used the same six-root pool, M1155 depth-2 rollout utility, common hidden-rack/bag worlds, and exactly 48 discovery rollout calls per view. The 32 held-out worlds were disjoint. Runtime was 29.0 seconds.

Sequential halving changed 5/12 selected roots. Held-out mean utility delta was **+0.177**, hierarchical view/world bootstrap 95% CI **[-3.362,+3.532]**. Early mean was +1.866; middle mean was -1.513. The p90 candidate/control discovery wall ratio was 0.965, within its preregistered ceiling, but the mean, interval, and middle no-harm gates failed. The candidate did not show a useful equal-call selection gain.

No rollout allocation, source, default, or champion changed. Do not retune this cohort. Next quantify whether hidden opponent rack information could materially change root decisions by measuring restricted-set hindsight regret on replayed games; treat actual racks as retrospective diagnostic data only. Artifacts: M1162 preregistration, frozen fixtures, runner, progress, and results JSON.
