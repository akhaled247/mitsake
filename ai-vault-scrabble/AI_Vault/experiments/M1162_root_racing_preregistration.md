# M1162 preregistration: equal-cost sequential halving for root search

**Route:** seedless frozen-position search diagnostic; no games or default change.

## Hypothesis

Fixed equal root sampling spends the same number of rollout calls on weak candidates as on likely winners. Sequential halving can reallocate the same rollout-call budget to stronger candidates, reducing root ranking error. This is distinct from M1155's added search ply: both arms here use the same two-ply rollout utility and candidate set.

## Frozen cohort and candidate set

Select six early (`bag >= 45`) and six middle (`20 <= bag < 45`) legal Mitsake decisions from `M1126_control` `game0` traces, one per independent cluster, scanning clusters 1–40 in ascending order. Require seven-tile racks, six legal KLV2 equity roots, public inventory conservation, and a legal recorded action. Candidate roots are the six KLV2-equity roots; if the recorded action is absent, retain the top five and add the recorded action. Freeze views/actions/root identities before worlds, outcome blind.

## Equal-call arms

Each rollout call uses M1155's unchanged depth-2 utility: root score minus opponent best-score reply plus own best-score counter and KLV2 leave. Both arms use common public hidden-rack/bag worlds.

- **Control:** evaluate all six roots on discovery worlds 0–7 (8 calls/root, 48 total), select highest mean.
- **Sequential halving:** evaluate all six roots on worlds 0–2; keep top three; evaluate those on worlds 3–6; keep top two by cumulative seven-world mean; evaluate those on worlds 7–15; select by cumulative 16-world mean (18+12+18=48 calls).
- Evaluate each selected action on the same held-out worlds 16–47 (32/view). No discovery worlds enter held-out estimates.

Use deterministic `M1162` world seeds. Measure wall time of each arm's discovery calls and p90 treatment/control ratio; equal rollout-call counts are not assumed to guarantee equal compute.

## Advance criteria

Advance only if sequential halving changes at least 3/12 selected actions; held-out mean utility delta is at least +1.0 with hierarchical view-then-world bootstrap 95% CI lower bound above zero; neither early nor middle mean is below -1.0; and p90 discovery wall-time ratio is at most 1.25. This is a proxy screen only, not a strength claim. Do not tune allocation, roots, or gates after outcomes.

## Integrity

Revalidate frozen legal roots and tile conservation before worlds and in every rollout. Persist all per-world values, stage survivors, wall time, and source/lexicon hashes. No match or official seeds. On any integrity failure, report no inference and preserve failed-run artifacts.
