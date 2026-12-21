# M1144 four vs eight depth-2 trials per root

Status: preregistered before cohort preflight and utility evaluation. This is a local decision-quality screen, not a strength or promotion test.

## Hypothesis

M1126 used four depth-2 rollout trials per root and showed only a small inconclusive competitive point estimate. Selecting from eight common discovery worlds per root instead of four may reduce sampling error enough to improve heldout utility under the same six-root candidate policy.

## Cohort

Use M1126 depth-2 Mitsake game0 traces, clusters 13-40. Outcome-blind deterministic selection: earliest eligible legal-play view per distinct cluster for each phase (early bag >=45, middle 20-44, late 7-19), then select four distinct clusters per phase and 12 distinct clusters total, earliest cluster first. Require a seven-tile rack, six or more legal plays, and the recorded actor action among regenerated legal roots. Freeze six highest static-equity legal roots, view/action hashes, and inventory before any rollout utility. If the full cohort fails, stop before utility and do not replace after results begin.

## Arms and worlds

On each view, use the same six roots and eight deterministic common discovery opponent racks. Control selects the root maximizing legacy depth-2 utility over the first four racks/root. Candidate selects over all eight racks/root. Both use identical utility, max-score opponent replies, root refill timing, tie order, and sampled racks. Evaluate both selected roots on 32 separate heldout common racks/view. No tuning or source integration.

## Gates

Advance the 8-trial candidate to an opt-in serious-opponent screen only if: action changes >=3/12; heldout mean utility delta >=+2 points with a hierarchical view/world bootstrap 95% lower bound >0 (10,000 resamples, seed 1144); every phase changes at least one action and no phase mean is below -2; p90 measured candidate/control selector-work ratio <=2.25; all 12 views and all sampled racks conserve inventory and every rollout completes. Any failure means no integration from this cohort. A pass cannot establish win rate or justify a champion default.

## Integrity and artifacts

All 12 fixtures and six roots are preflighted/frozen before utility evaluation. Eight discovery and 32 heldout opponent racks are sampled uniformly without replacement from each actor-visible unseen pool; both roots and arms share each rack sample. No official seeds or full games. Persist per-view/per-world values, progress, KLV2/source hashes, summary, and closeout.
