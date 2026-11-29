# M844 correction 01: selected mechanism was not novel

This post-disposition audit found that the M844 slate failed to inspect directly relevant project evidence before selecting candidate A. The score-conditioned rack posterior was not a new mechanism:

- The engine already implements `observed_play_posterior` and `counterfactual_choice_filter` in `opponent_belief.py`, including legal-move softmax likelihoods over candidate hidden racks.
- EX-222 tested the observed-play posterior against pinned Macondo. Its 20-game confirm was ambiguous (+5.2 mean, 95% CI [-28.5,+38.9]); updates were diffuse (mean ESS 139.7/256) and posterior sampling consumed 846.4 seconds.
- M528's 232-state retrospective calibration at temperature 3 worsened rack Brier by 7.12% relative to uniform; only 1/10 seed groups improved, and the preregistered predictive gate failed.
- EX-230's counterfactual-choice filter screen was crushed at -43.2 points/game over five games; it was rejected without confirmation.
- M638 did find a narrow early-high-phase predictive gain, but this is a phase-specific rack-prediction result, not evidence for the new M844 policy or general playing strength.

The original M844 preregistration therefore repeated an established opponent-action-likelihood family with a different small synthetic policy/lapse and fixture. That is not a materially distinct algorithmic hypothesis. The 30-second resource stop remains factually correct and produces no M844 action values; it is not a negative result. Reclassify the M844 selection as **redundant candidate / selection-audit failure**, preserve the frozen code and logs for provenance, and do not rerun, tune, integrate, or use the M844 toy outputs as evidence. No opponent-rack or strength claim is added.

The process lesson is also narrower than initially stated: M844's parent watchdog terminated the worker, but empty child stdout/stderr means it provided no diagnosis of lexicon load, legal move generation, or posterior cost. Stage-level instrumentation must be frozen and tested before any future expensive worker.

Authoritative evidence: `EX-222_observed_play_rack_posterior_results.md`, `M-528_macondo_rack_posterior_calibration_results.md`, `EX-230_counterfactual_move_choice_belief_results.md`, `M-638` artifacts, `mitsake/scrabble_engine/opponent_belief.py`, and `mitsake/scrabble_engine/agents.py`.
