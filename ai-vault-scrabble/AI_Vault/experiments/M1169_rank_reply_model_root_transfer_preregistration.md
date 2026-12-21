# M1169 preregistration: rank-based reply policy root transfer

**Question:** Does replacing expected max-score replies with the independently validated rank-policy expected reply score change root choice and improve held-out exact-rack utility?

## Frozen cohort and estimators

- Use M1126 control-arm clusters 25–30, the only six-cluster block not used in M1166–M1168. Freeze one early (`bag>=45`) and one middle (`20<=bag<45`) eligible Mitsake play view per cluster, earliest eligible trace order within phase. Require 12 views, six clusters, 6/6 phases.
- Before reading exact Quackle racks, freeze the public view, actual root, six-root action set (top-six KLV2 equity, replacing the sixth with the recorded root if absent), and 32 deterministic public opponent-rack samples/view. Verify the recorded root is legal.
- Baseline root selection maximizes `root score + KLV2 leave - public-sample mean max-score reply`, matching current depth-2 reply semantics. Candidate selection maximizes `root score + KLV2 leave - public-sample mean reply score`, where each legal reply has probability proportional to `exp(-0.262*(rank-1))` under `score + KLV2 leave`, with M1165 ties.
- After freezing, reveal the exact Quackle rack at the following Quackle decision-start. Evaluate **both selected roots** on that exact rack under the same rank-policy expected reply score. Exact-rack candidate-minus-baseline utility is the primary held-out transfer metric. A common root set and exact board/rack transitions are mandatory.

## Advance gate

Advance to an opt-in native implementation only if the rank-selected root gains at least **+1.0 point/view** in mean exact-rack rank-policy utility, paired cluster-bootstrap 95% CI lower bound is >0, it changes at least **3/12** roots, and neither phase has mean gain below **-1.0**. Report selection frequency, public predicted utility, exact-rack gains, work/runtime, and all legality/inventory checks. Failure means no integration or threshold changes on these views.

This is a 12-view development proxy under an estimated action policy, not observed counterfactual play, win probability, strength, or promotion. No game seeds, production defaults, or Macondo panel changes.
