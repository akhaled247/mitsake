# M1167 preregistration: calibrated reply policy vs max-score reply prediction

**Question:** Does M1165's held-out geometric-rank action model better predict Quackle's actual immediate reply score than the max-score reply policy currently used by Mitsake's depth-2 search?

## Frozen split and model

- Fix `lambda=0.262` from M1165; no refit.
- Public cohort: M1126 control-arm clusters 13–24, one eligible Mitsake play view per distinct cluster. Clusters 13–18 use the first eligible early view (`bag>=45`); clusters 19–24 use the first eligible middle view (`20<=bag<45`). Require all 12 positions and 6/6 strata. Freeze public views, selected Mitsake actions, and deterministic public-rack sample IDs before reading Quackle private racks or reply scores.
- At each public view, sample 64 opponent racks without replacement from public unseen inventory. On the board after the recorded root, enumerate legal Quackle replies for each rack. Candidate expected score uses geometric probability by `score + KLV2 leave`, ranks and ties identical to M1165. Baseline is expected maximum immediate score on the same sampled racks, matching the current depth-2 max-score reply model. Also calculate both predictions conditional on the retrospectively revealed exact Quackle rack as a diagnostic.
- Outcome is the actual Quackle immediate reply score on the recorded root. Verify exact rack/action legality, public rack support, recorded score, and tile inventory before scoring.

## Gate and limits

Primary metric is per-view absolute error of the **public-sample expected reply score** against Quackle's actual score. Advance to a root-transfer screen only if the rank model lowers mean absolute error by at least 1.0 point, paired cluster-bootstrap 95% CI lower bound is >0, public predicted scores differ by at least 1 point on 3 or more views, and neither phase has negative mean error improvement. Report bias, exact-rack conditional MAE, phase metrics, legal-action/rack checks, and runtime.

This is reply-score prediction on 12 development positions, not root strength, win probability, or promotion. Exact racks and actual replies are retrospective scoring labels only. No production/default changes, matches, or seeds. If any integrity condition fails, stop with no inference.
