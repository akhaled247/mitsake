# M1480: majority-of-three independent depth-1 searches development diagnostic

**Status: preregistered before execution; development-only; no official seeds.**

## Question and evidence

M1464 found the champion 4-trial depth-1 decision changed across independent
seeds on 7/36 retrospective roots (5/18 loss-time roots), while leaving most of
the 2,000 ms clock unused. M1465 tested pooled 6x16 trials and failed external
confirmation (-0.0375 MP). Majority voting across independent 4-trial searches
is a distinct variance-reduction mechanism: instead of pooling samples into one
argmax, it takes the modal action of three independent champion searches. It
may suppress seed-specific outlier overrides while preserving the per-search
guard semantics.

## Fresh local cohort and arms

- Generate fresh local NWL23/WESPA-double games with seeds
  `914800001-914800120`, applying three ordinary `GreedyAgent` choices to each
  unfinished game, and retain the first 48 resulting public roots (no outcome
  read for selection). No M1476/M1477/M1478 root is reused.
- Each root runs three independent champion `SearchAgent` calls (6 candidates x
  4 trials, depth 1, equity pool, max-score reply, legacy utility, exact
  endgame threshold 6, score-sacrifice guard on, 2,000 ms deadline, 20 ms
  reserve, cooperative movegen deadline), with independent seeds
  `148000000 ^ (root_index << 8) ^ replicate`.
- Control action = replicate-0 action. Candidate action = majority action when
  at least two of the three replicates agree; if all three actions are
  distinct, candidate = replicate-0 action (three-way tie preserves control).
  Candidate decision wall is the sum of the three calls (2000 ms p95 / 2050 ms
  max clock gate).

## Evaluation and gate (development only)

For each root draw 4 paired physical worlds deterministically from the public
unseen multiset (world seeds `148020000 + root_index*4 + world_index`), apply
either action in the same world, and finish both with the frozen M1378
static-equity rank-one continuation. Report paired terminal MP and spread
deltas per root with 20,000 root-cluster bootstrap resamples (seed 148000123).
Gate (for considering a separate native implementation/preflight only):
at least 5/48 action changes, candidate p95 <=2000 ms and max <=2050 ms, mean
MP delta >= +0.02 and 95% CI lower bound >0. Any failure closes this
majority-ensemble route on this cohort without retuning. No official seed
reservation, engine/default change, or strength claim is made by this
diagnostic.
