# M1273 native root error decomposition

Date: 2026-12-21

## Question and scope

On unused outcome-blind M1126 public development views, does the production
native 6-root × 4-trial depth-one choice lose value mainly through unstable
sampling, root-evaluator mismatch, candidate admission, or the score-sacrifice
guard? This is a development diagnostic only. It is not an external strength
comparison and cannot change champion defaults.

The 12 M1126 views selected by M1254 are excluded by cluster/game/bag identity.
No M1253 protocol results, outcomes, or result artifacts are inputs. No game,
official seed, Macondo run, or NWL23 transfer is authorized by this diagnostic.

## Frozen method

- Use four outcome-blind public play views from each M1126 phase: early (bag
  >=45), middle (20-44), and late (7-19), selected at fixed evenly spaced
  quantiles from eligible views after excluding M1254's exact 12 positions.
- For each view, run 16 paired independent RNG streams through the production
  Rust SearchAgent, six equity roots and four trials, with score guard off/on.
  Require exactly 24 completed simulations per call and legal root membership.
- Independently reconstruct production `equity` six-root support and the
  broader `equity_score_union` support. Evaluate all union roots on 64 common
  hidden-world samples using the existing depth-two legacy reference evaluator.
  The first 32 worlds choose the reference-best production-six root and diagnose
  omission; the last 32 score repeated native choices and the discovery choice.
- Report mean modal root share by guard setting, guard override rate, number of
  views where the discovery-best union root lies outside production six, its
  held-out value difference, and native choice held-out value difference from
  the discovery-best production-six root. Report view-level rows and hashes.

## Interpretation fixed before execution

Low raw modal share with negative held-out native-choice difference supports
costly sampling noise. High modal share with negative difference supports
stable evaluation/search bias. Frequent outside-six discovery winners with
positive held-out delta supports candidate admission loss. Guard override
frequency is descriptive; it is not itself evidence of improved decisions.
The reference is a 32-world split estimate of a depth-two legacy objective,
not game outcome truth. No strength or adoption claim follows.

Any code change or external match requires a new route and its own prospective
criteria. No thresholds will be retuned after observing these results.
