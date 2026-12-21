# M1265: pairwise move-value model screen

Date: 2026-12-21

## Question

Can a compact, public-only linear pairwise model trained on sampled continuation
value differences select better moves than the current native 6x4 choice on
held-out M1126 development positions?

## Frozen design

- Use one median playable public view from game 0 of each of the 40 M1126
  control clusters. Freeze views and trace hashes before any continuation
  values are computed.
- Split by source cluster parity: even clusters train the model; odd clusters
  are held out. No position or game crosses the split.
- Both arms choose among the same six current equity-ranked legal roots. The
  baseline is one native SearchAgent depth-1 6x4 choice with score guard on.
- Training labels are paired common-world native depth-2 root-value differences
  over 16 worlds per training view. The model is ridge regression with fixed
  alpha 1.0 on pairwise differences of eight public move features: immediate
  score, leave value, tile count played, leave length, leave vowel count,
  leave S count, leave blank count, and exposure penalty. No feature or
  hyperparameter selection uses held-out results.
- Compare the model-selected legal root with the fixed baseline action on 32
  fresh common-world native depth-2 values per held-out view. Compute a
  source-cluster bootstrap interval over odd clusters.

## Gate and limits

Advance only to a separate implementation/confirmation design if the
held-out model-minus-baseline mean value has a two-sided 95% cluster bootstrap
lower bound above zero, every position and planned reference world completes,
all selected actions are legal, and model inference p95 is below 1 ms per
position. Failure rejects this model/features on this cohort. No threshold,
feature, or cohort changes after results are observed.

This is a development proxy screen, not a strength claim or champion test.
The native depth-2 value is an imperfect teacher; the model does not observe
hidden tiles and may not improve decisions under a real game clock.

Seeds: train-world 126501021; held-out reference 126501121; baseline choice
126501221; bootstrap 126501321. No official match seeds or outcomes are used.
