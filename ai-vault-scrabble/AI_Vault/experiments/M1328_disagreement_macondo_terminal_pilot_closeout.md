# M1328 closeout — outcome-blind policy disagreement pilot

## Result

The Macondo adapter smoke passed (1,392 ms). The preregistered activation gate passed: 9/16 fresh roots changed action (56.25%). All 72 paired terminal continuations completed and passed public replay, move-score and tile-conservation checks. Actor match-point transitions were 4 current-only wins, 30 ties, and 2 static-only wins.

Including unchanged roots as zero, mean match-point delta was +0.03125 with root-cluster bootstrap 95% CI [-0.03125, +0.09375]. Mean spread delta was +8.03125. The interval includes zero, so the local value gate failed. Mean full terminal-game elapsed time was 8.883 seconds, maximum 17.847 seconds; total runner elapsed was 644.36 seconds.

## Decision

**CLOSED / NO VALUE SIGNAL.** Do not claim Mitsake strength gain or change a default. M1327's retired cohort was excluded. No hidden worlds or word-bearing traces were persisted. Continue to the distinct constrained-score-guard selector hypothesis from `LUNA_ENGINE_IDEAS_05.md`; first measure eligible-root cardinality and real decision activation cheaply, then run fresh terminal games only if activation supports it.
