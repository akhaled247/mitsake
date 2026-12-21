# M1181 integrity closeout

**INTEGRITY LIMIT / NO ADVANCE.** The runner produced 40 legal current-engine decisions. At 32 trials it changed 20/40 actions (17/20 early; 3/20 mid), with median decision wall 494 ms versus 68 ms for four trials. These are exact reproducible outputs on the frozen M1099 public views.

The preregistration claimed the two budgets used nested worlds because they shared an agent seed. That is false for the normal `pair_trial_samples=False` path: candidates consume the shared RNG sequentially, so increasing the first candidate from four to 32 trials changes the worlds subsequently assigned to other candidates. Thus the result cannot isolate trial count with the registered paired-sampling condition. The 20/40 difference is retained as descriptive mechanism evidence only; do not treat the predeclared 20% threshold as passed or use it for an advance claim.

No engine source, defaults, matches, or official seeds changed. M1182 uses disjoint M1126 public positions, explicitly enables common root worlds in both arms, and scores selected actions on a separately seeded holdout rack sample.
