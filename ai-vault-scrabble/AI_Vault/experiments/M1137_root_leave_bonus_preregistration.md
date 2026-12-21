# M1137 fresh-cohort root-leave bonus screen

Status: preregistered before selecting the cohort or running any rollout utility. M1136 was retired on a fixture-integrity stop; its two partial rows are excluded. M1137 uses different M1126 clusters.

## Hypothesis

The M1126 depth-2 policy selects lower common-KLV rack leaves than Quackle and than its own static-equity alternatives. A fixed **0.5 × KLV2(root leave)** bonus added to rollout mean may recover rack-retention value without replacing continuation evaluation. This is a local decision-quality screen, not a strength test.

## Cohort and preflight

Use M1126 depth-2 Mitsake decision traces from clusters **25–40** only. Deterministically select four early (bag >=45), four middle (20–44), and four late (7–19) legal-play views from 12 distinct clusters, earliest eligible trace view within cluster/phase. Selection may inspect only public start view, actor/action legality, cluster and trace order; never game result or another actor's rack.

Before computing any rollout utility, preflight and freeze the entire 12-view cohort: regenerate all legal moves, require at least six per position, freeze the six highest local KLV2 static-equity roots and their IDs, and persist view/action hashes and root counts. If any condition fails, stop the entire screen before any utility evaluation and close as no inference. Do not replace views after partial utility results.

## Arms and common worlds

Control selects the root with highest mean legacy EX-017 depth-2 utility over 16 discovery opponent racks. Candidate uses the same mean plus exactly 0.5 times KLV2 value of the root's post-play leave before refill. Both use the same six roots, 16 discovery worlds, max-score reply policy, utility, tie break (frozen static-equity order), and 32 held-out worlds per view. World IDs are deterministic hashes; all roots and both arms share each sampled opponent rack. On held-out worlds, evaluate both selected actions using unchanged legacy depth-2 utility. No tuning, source integration, or champion-default change is allowed by this screen.

## Gates

Advance only if action changes in >=3/12 views; mean held-out utility delta >=+2.0 with hierarchical view/world bootstrap 95% CI lower bound >0 (10,000 resamples, seed 1137); every phase changes at least one action and no phase mean is below -2.0; p90 candidate/control per-view selection-work ratio <=1.10; and every public view/sample conserves tile inventory. Otherwise close with no engine source change. A pass is a proxy-quality signal only and cannot establish strength.

## Reproducibility

Persist preflight fixture/root manifest before utility evaluation, source and local KLV2 hashes, progress, per-world results, and closeout. No match seeds are reserved or used; outcomes remain unopened in cohort selection. Do not alter criteria after results.
