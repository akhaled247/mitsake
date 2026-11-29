# M858: three-family selection slate and prior-art audit

**Date:** 2026-11-22. The two previous substantive cycles were Search-family (M853/M855); M854 was a protocol repair and M857 was corrected as redundant CVaR arithmetic after source/history audit. M859 therefore leaves Search.

## Candidate slate

| Family | Candidate | Evidence and novelty | Expected information / strength impact | Cost and uncertainty |
|---|---|---|---|---|
| Compute allocation, sampling, metareasoning | Exact two-step adaptive computation planning where the first-query output changes which second query is valuable | M412 and M691 test approximate/myopic allocation and failed their regret gates; M843 is exact single-signal VOI, exploratory due pre-freeze execution. Registry/code audit found no exact two-query contingent policy test. | High information on whether non-myopic complementarity can matter; possible future search allocation benefit, but no direct strength evidence. | Tiny exact finite fixture; transfer to noisy Scrabble action-value estimates is uncertain. |
| Belief state / hidden-information modeling | Joint posterior over opponent rack and latent response style | M840 tests persistent latent exchange-policy inference and failed its Brier gate; M634 and M844 cover other play-conditioned inference. | Potentially large strength impact, weak next-step information given overlap and prior failures. | Requires defensible action likelihood, calibrated labels, fresh local-data pipeline. |
| Evaluation / utility | Score-conditioned terminal win probability versus spread utility in late game | M849 attempted an exact comparison but was invalidated by reused fixture provenance and recursive timeout; it produced no objective evidence. | Directly relevant to win probability, but narrower than broad playing strength. | Exact late-game state extraction and score/tie accounting are nontrivial. |

## Selection

Select the Compute candidate for seed-free Tier 1 only. The four-state, three-query, two-computation fixture predicts dynamic value 1, myopic-first and best-static-pair values 3/4, and no-computation value 1/2. An independent exhaustive policy oracle plus null and utility-shift controls are required. This is a conceptual stepping stone, not a Scrabble value estimate or production proposal.

## Prior-art and external-source audit

- Inspected `mitsake/scrabble_engine/m843_decision_voi.py`, its script/tests: exact one-signal value and entropy comparison; not sequential planning.
- Registry/code history: M691 is repeated one-step Gaussian paired-scenario VOC with early stopping; development regret gate failed and heldout remained sealed. M412 uses one-step expected-terminal-maximum paired knowledge gradient; regret was worse than paired-sequential on its registered roots.
- Registry audit: M840/M634/M844 constrain the Belief alternative; M849 has no valid objective outcome.
- Sezener & Dayan, UAI 2020, https://proceedings.mlr.press/v124/sezener20a.html: dynamic computation value in MCTS addresses future computations and actions, under that paper's bounds/assumptions. Russell & Wefald, 1991, https://doi.org/10.1016/0004-3702(91)90015-C: decision-theoretic value of computational actions. These motivate, but do not validate, this fixture or Scrabble transfer.

**Disposition:** selected M859. No seeds, Scrabble games, model inference, integration, or strength claim. A pass only validates the registered finite-horizon mechanism.
