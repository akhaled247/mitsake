# M442: Pruned rack-mobility evaluator diagnostic

## Objective

M441 found a strong descriptive association between leave-rack legal mobility and next-turn slate width on six synthetic fixtures, but exhaustive mobility scoring cost about 1.24 seconds per candidate. M442 tests whether a cheap candidate shortlist retains the exhaustive mobility choice.

## Frozen procedure

- Recreate the same six synthetic legal-board/rack/draw fixtures from M441. This is development data, not independent confirmation; no game seeds or historical traces are used.
- For each fixture, rank legal plays by static equity and immediate score, retain the union of each ranking's top four, and evaluate exact leave-rack mobility only for this shortlist (at most eight candidates).
- Compare the shortlisted mobility choice's next-turn slate width with the exhaustive M441 mobility choice and score-greedy choice. The exhaustive M441 aggregate summaries are the fixed synthetic reference; do not inspect or use any game outcome data.
- Measure shortlist mobility evaluations and wall time. Store fixture-level widths and aggregate retention only; no candidate identities, words, scores, or per-candidate values.

## Decision gate

Pass if the shortlist retains at least 95% of the exhaustive choice's next-turn slate width on average, strictly beats score-greedy on at least four of six fixtures, and runs in at most 60 seconds total. A pass only licenses preregistering an independent fresh-seed source pilot. A fail rejects this shortlist; it does not falsify the rack-mobility signal.
