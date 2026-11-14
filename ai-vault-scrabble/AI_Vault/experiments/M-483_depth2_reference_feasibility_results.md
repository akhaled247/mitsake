# M483 results: full-depth-2 reference feasibility

**Disposition: feasibility passed; one-state diagnostic only.** The fixed-world Rust depth-2 evaluator is practical enough for a broader held-out study. This result establishes no posterior decision value, playing strength, or promotion evidence.

## Frozen procedure and outcome

The frozen state was the first posterior-updated M482 state (seed 20268178, game 0, state index 2, turn 14), retained as development data. Candidate IDs exactly matched the M310-audited top-12 `equity_score_union` slate. We rebuilt the 64-particle tau-3 posterior from public transitions, generated 32 posterior and 32 uniform opponent rack worlds, and evaluated every candidate on every world using `native_diagnostic_depth2_trial_value` with production `legacy` transition and common refill RNG streams.

All 768/768 calls returned finite values (384 per belief arm) in 18.452 seconds, below the frozen 300-second cap. Posterior construction took 260.36ms. This demonstrates feasibility for a 15-state screen at similar state complexity, not for all possible boards or search phases.

Two preflight attempts stopped before any native evaluation call: the initial freeze lacked repository-local import setup, and the corrected script imported before setting `sys.path`. Both were preserved with addenda. The final freeze was verified before the successful run; no production code or defaults changed.

## Next experiment

M482's one-reply proxy showed only 1/15 reference action changes. M483 shows that evaluating full-depth-2 action values on rack worlds is practical, so the next high-value test is fresh-state posterior-versus-uniform decision regret under this full-depth-2 model. Do not use M483's single state as confirmation. Reserve fresh seeds before preregistration; next seed is 20268183.

## Artifacts

- Preregistration: `M-483_depth2_reference_feasibility_preregistration.md`
- Final freeze: `M-483_depth2_reference_feasibility_freeze3.json`
- Raw result: `M-483_depth2_reference_feasibility.json`
- Runner: `mitsake/scripts/m483_depth2_reference_feasibility.py`
- Preflight log: `M-483_execution_addendum1.md`, `M-483_execution_addendum2.md`, first two freezes
- Divergence record: `M-483_paradigm_divergence.md`
