# M-989: partial sampling in the production rack draw

**Question.** Does drawing only the required opponent rack tiles reduce the cost of Mitsake's legacy production sampler without changing its uniform-without-replacement distribution?

**One change.** In `scrabble_engine.agents._sample_tiles`, replace full-pool shuffle plus prefix slicing with `Random.sample` of the required count. Preserve current behavior when the requested size exceeds pool size. This extends the already measured M-974 direct-draw mechanism into the production sampler used by SearchAgent paths; M-975 did not reach a decision because its frozen position/lexicon inputs failed hash verification.

**Gates.** Focused sampler tests must pass, including multiset legality, blank handling, requested/short-pool sizes, and deterministic seeding. Run a small alternating direct-call profile at unseen-pool sizes 20/40/80 with rack size 7. Retain the change for further whole-decision evaluation only if all correctness checks pass and the median candidate/control wall ratio is below 0.75 in each pool size. This microprofile supports only draw-cost evidence, not complete decision/game time or playing strength. If the gate fails, revert only this function change and record the result.

No game, Macondo, official seed, champion/default promotion, or strength claim is part of M-989.
