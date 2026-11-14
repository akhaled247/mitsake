# M441 rack-mobility mechanism diagnostic

The corrected six-tile fixtures completed in 177.546 seconds, just inside the preregistered 180-second cost limit. The 143 candidate evaluations showed pooled Spearman rho **0.935** between leave-rack mobility and next-turn slate width. Mobility selection beat score-greedy on all six fixtures and static equity on four of six.

This passes the preregistered synthetic mechanism screen. It is not a natural-game or strength result. Cost is still high: about 1.24 seconds per candidate on these Python move-generation fixtures, so evaluating the full candidate slate in a game policy is not practical without pruning. M442 will test a top-four-by-equity plus top-four-by-score mobility shortlist against M441's synthetic exhaustive choices. Any source pilot requires fresh preregistered seeds.

No game seeds or historical traces were used. No move words, score values, candidate identities, M431 outcomes, validation data, or test data were analyzed.
