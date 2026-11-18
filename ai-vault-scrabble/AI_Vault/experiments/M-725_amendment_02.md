# M725 amendment 02: fixed end-to-end runtime fixtures

**Recorded before fixture collection.** Add one seed-free runtime fixture game per frozen Macondo profile: HASTY seed **7250001**, SIMMING seed **7250002**. Run the same pinned panel/runtime path as the target cohort, but one game per profile. Freeze and integrity-audit the turn streams, replay legal actions, and execute the prequential scorer only as a runtime/shape check; discard numeric likelihoods and do not use them for model or threshold decisions. Retire both fixture seeds after one attempt; no replacements.

These fixture seeds are disjoint from target seeds 20296718-20296757. The fixture gate checks collection completion, action replay, profile/model identity, no rack leakage, positive eligible-action support, finite posterior/log-likelihood output, and bounded runtime. It does not substitute for target support or statistical evidence. Source/model freeze and target seed reservation remain after the fixture passes.
