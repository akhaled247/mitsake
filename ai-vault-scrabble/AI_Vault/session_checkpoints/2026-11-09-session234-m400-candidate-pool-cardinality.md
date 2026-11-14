# Session 234 ? M-400 candidate-pool cardinality invalid

M-400 used fresh seeds 20267020-20267059; watchdog completed 40 games in 8,209s. M-310 passed 40/40 with no exclusions/privacy violations and 469 unseen checks. Analysis attempted all roots: 37 complete, two timeouts/reaped, one integrity error. Root 33 (seed 20267052, game32, turn20) had 32 legal candidates, below the exactly-48 frozen pool. Post-failure candidate-generation-only diagnostic confirmed native/Python order parity, uniqueness, and narrow12 prefix; zero evaluator calls on the failed root. No primary estimate or strength inference.

M-401: fresh seeds 20267060-20267099; use actual ranked pool cardinality 20?48 and matching holdout oracle, with below-20 roots ineligible before evaluator calls. Keep 96 discovery calls, 64 shared holdout worlds, and existing timeout/minimum-root gates. Use rebuilt Mitsake venv.

Artifacts: M-400 report/result/progress, M-310 audit, source freezes, 37 root summaries/events, post-failure diagnostic, and manifest. Champion/defaults unchanged.
