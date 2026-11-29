# M857 selection correction 01: mechanism already exists

**Classification:** candidate-selection error; no novel-algorithm or strength result. Recorded after source-level and experiment-registry audit, before any M858 position data or seeds.

## Finding

M857 selected score-conditioned lower/upper tail utility as if the decision mechanism were new. It is already implemented in `mitsake/scrabble_native/src/search.rs` behind `depth2_objective="margin_cvar25"`, with matching Python guards and diagnostics in `mitsake/scrabble_engine/agents.py`:

- `empirical_lower_cvar` and `empirical_upper_cvar` use the same sorted empirical fractional-boundary rule at alpha 0.25.
- `margin_cvar_state_band` chooses lower-tail CVaR for a clear lead, upper-tail CVaR for a clear deficit, and mean spread near parity.
- The `margin_cvar25` route applies those values to sampled depth-2 action outcomes with a 16-sample eligibility floor and uniform allocation.

This is close prior implementation to M857's proposed score-conditioned lower tail when tied/ahead and upper tail when behind. M857's isolated Python module differs at the parity boundary and is not integrated; those boundary changes are too small to establish a materially distinct algorithm.

## Historical evidence missed during selection

- M630 already preregistered state-conditioned tail direction after auditing EX-253's lower-tail CVaR and EX-223's win-probability objective. Its first screen stopped on a runtime cap before outcomes were opened.
- M631 repeated the existing margin-tail utility on fresh screen seeds. It passed integrity and compute matching; paired spread was +17.6 with a very wide 95% CI [-158.43, +193.63], so strength remained unproven. The conditional confirmation stopped before the first game because it froze the wrong Python interpreter; no confirmation outcome exists.
- The M630 prior-work audit explicitly warned that the mechanism was not a fresh CVaR family. Those artifacts should have been located before M856 selected the candidate.

Sources: `mitsake/scrabble_native/src/search.rs` (`empirical_lower_cvar`, `empirical_upper_cvar`, `margin_cvar_state_band`, `margin_cvar25` selector); `mitsake/scrabble_engine/agents.py` configuration validation and diagnostics; `experiments/M-630_tail_utility_prior_work_audit.md`; `experiments/M-631_screen_results.md`; `experiments/M-631_confirmation_runtime_failure.md`.

## Disposition

Preserve M857's 20-test result as a correct isolated implementation check of finite CVaR arithmetic, but relabel it **redundant mechanism validation**, not an algorithm discovery or transfer authorization. Do not proceed to an M858 Scrabble transfer for this candidate. Do not integrate the M857 module or tune the existing `margin_cvar25` implementation on M631's screen data. M631's screen remains descriptive/inconclusive; its failed confirmation block remains retired and cannot be rerun or replaced under that registration.

The selection process failed its prior-art audit. Keep Search streak at two pending a genuinely new substantive hypothesis. Before the next implementation/data, run a new three-family slate with repository-wide source/registry auditing for every candidate, including a code-symbol search and experiment-family history check.

No new data, seeds, games, source modifications to the production CVaR path, or champion/default changes occurred during this correction.
