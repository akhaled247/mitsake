# Session 134 — EX-243 fidelity failure; EX-244 guided SMC preregistered

## State

- HEAD remains `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree is dirty and the panel JSON revision does not include these uncommitted changes.
- The owner-approved exploration policy applies after EX-239: integrated hypotheses and up to 6,000 ms per Mitsake decision; 8-hour effort ceiling; 2-hour five-game screen; combined 20-game treatment/control exploration confirm capped at 4 hours. Formal promotion remains frozen to the EX-182 1,200 ms court and the existing significant-win criterion.
- Rung 13 remains **BLOCKED**.

## EX-243 disposition

Treatment screen: 5 games, 2–0–3, mean spread **+19.2**, 95% CI **−91.67 to +130.07**, score rate .40, 952.8 s. Matched EX-182 control screen: 0–0–5, mean spread **−87.6**, 95% CI **−141.01 to −34.19**, score rate .00, 997.4 s. Screen difference +106.8 is descriptive across separate seed blocks and does not support inference.

A targeted replay on seed `20264486` logged fallback reason `persistent_posterior_below_16` on 9/11 search decisions; only one update advanced history to length one and none resampled. This is an implementation-fidelity failure, so no confirm or hasty-cgp guardrail was run. Treatment timeline has 124 turns. Control timeline replay produced no rows: the Macondo helper stopped responding during its first replayed move, then the wrapper hung; it was stopped and recorded incomplete. EX-243 seed blocks `20264486`–`20264520` remain consumed/reserved and must not be reused.

EX-243 full pytest: 457 passed, 1 skipped; pre-change was 452 passed, 1 skipped. Focused posterior tests: 9 passed; rollout suite: 28 passed. EX-243 did not modify Rust sources.

## Next

M-258 surveyed guided SMC proposal distributions and exact target-to-proposal correction. EX-244 seeds were registered before preregistration:

- Treatment screen `20264521`–`20264525` (5 games); control screen `20264526`–`20264530` (5 games).
- Treatment confirm `20264531`–`20264540` (10 games); control confirm `20264541`–`20264550` (10 games), combined 20 games if eligible.
- Hasty-cgp guardrail `20264551`–`20264555` (5 games).

The treatment's sole primary intervention is an action-conditioned rack-particle proposal with exact importance correction, including ancestor-specific proposal normalization. EX-222 likelihood and temperature remain fixed. Do not run strength panels unless exact toy-state enumeration, tile conservation, hidden-rack isolation, history persistence, and Rust consumer parity pass. Use up to 6,000 ms in exploration, with a two-hour screen cap and four-hour combined confirm cap. Keep the official promotion court and quality floors unchanged.

Records: [`EX-243 results`](../experiments/EX-243_persistent_rack_smc_results.md), [`EX-244 preregistration`](../experiments/EX-244_action_conditioned_smc_preregistration.md), [`M-258 survey`](../experiments/M-258_action_conditioned_particle_survey.md).
