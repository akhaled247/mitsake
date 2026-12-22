# M1335 closeout — bagless exact extension activation

The registered cohort required 32 bag-empty public roots with 7–8 total rack tiles. Only **8/32** fresh max-score self-play seeds produced an eligible state, so the cohort-size gate failed. On those eight roots, threshold-8 exact search completed 5 decisions and changed 5 actions; mean candidate decision wall time was 1,082 ms. No forced-action value stage ran.

**CLOSED / INSUFFICIENT ELIGIBLE ROOTS / NO VALUE INFERENCE.** Do not infer an endgame gain from the eight-root diagnostic. No hidden assignments or outcomes were used, and no engine/default change was made.

Evidence: `M1335_bagless_exact_extension_preregistration.md`, `M1335_bagless_exact_extension.json`, and `mitsake/scripts/m1335_bagless_exact_extension.py`. A separate outcome-blind scan of M1331 public turns found 55 bag-empty 7–10-tile decisions across 30 clusters, 49 remaining after excluding every M1332-selected root; a competitive-state-cohort design is the next viable route.
