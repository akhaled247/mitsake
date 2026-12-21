# M1269: common rack pairing at fixed 6x4 work

Date: 2026-12-21

## Question

Does using four identical sampled opponent racks across six legal root moves
improve depth-one 6x4 move selection over 24 independent rack samples, when
both arms use the same root set, score-sacrifice guard, and 2,000 ms decision
clock? This isolates common random numbers from M1259's extra top-three trial.

## Frozen development cohort

- Use one public view from game 0 of each M1126 control cluster (40 source
  clusters), with 13/13/14 clusters assigned to early/middle/late by cluster
  order. Select the available playable view closest in bag count to 50, 32,
  or 12 respectively.
- Exclude exact source views used by M1254 or M1265. Freeze trace path, line,
  public view, and SHA-256 before evaluation. Do not read game outcomes.
- Each view must have at least six legal equity roots.

## Arms and estimand

- Control: native Rust SearchAgent, six equity roots, four independent
  opponent-rack samples per root, score-sacrifice guard enabled.
- Treatment: identical settings and exactly 24 root-world evaluations, using
  four common opponent-rack samples across all six roots
  (`pair_trial_samples=true`, `pair_trial_extra_roots=0`).
- Run 16 paired choice seeds per view, same seed in both arms. Use a 2,000 ms
  total decision deadline and 20 ms reserve. Alternate arm order by replicate.
- Evaluate all six roots on 32 fresh common opponent racks per view with the
  existing native depth-2 legacy value. These worlds are independent of choice
  draws and are only a development reference, not game outcomes.
- Primary effect: treatment-selected root minus control-selected root in mean
  held-out reference value, averaged over views, paired choice replicates, and
  reference worlds. Bootstrap source clusters, then choice replicates and
  reference worlds, with 20,000 resamples.

## Advance gate and limits

Advance only to a separately preregistered external strength comparison if the
two-sided 95% hierarchical bootstrap lower bound exceeds zero, all paired
decisions select legal roots and complete exactly 24 evaluations, no decision
exceeds 2,000 ms, and treatment/control decision-wall geometric mean ratio is
at most 1.05. Keep every threshold and sample count fixed after results.

This is a development proxy screen. It cannot support a strength claim, a
champion/default change, or any use of M1253 outcomes. It uses no official
match seeds.

Diagnostic seeds: choice 126903021, held-out reference 126903121, bootstrap
126903221. The seed domains are separate from prior M12xx work.
