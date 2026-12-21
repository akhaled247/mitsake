# M1240 preregistration: clocked CRN partial-rack sampling

## Hypothesis and prior evidence

M-1005 found that common random numbers plus native partial opponent-rack draws changed 3/12 roots and reduced independent held-out spread regret by +0.535 points/view, with wall geomean ratio 0.873. That result used 12 roots × 64 trials and a 6 s cap, so it does not show the package is useful at Mitsake's live 6-root × 4-trial, 2 s decision budget. Test this exact mechanism at the live work budget before spending official match seeds.

## Cohort and arms

Generate 12 fresh deterministic public positions: NWL23 `Game.new(seed)` followed by four `GreedyAgent` plies, with the current player's rack and public board only. Seeds are `124020001`–`124020012`; these are local position-generation labels, not official match seeds. Exclude only a position that fails the preregistered integrity/setup checks, and stop the run rather than replace it.

Both arms use Rust, six roots, four depth-2 trials/root, `equity_score_union` candidate pool, legacy spread utility, max-score reply, one serial worker, and a 2,000 ms decision cap. Control uses independent full-pool opponent-rack draws. Candidate changes only `pair_trial_samples` and `search_native_partial_opponent_rack` to true. Run each arm twice from identical state and seed; repeated actions and completed work must match within arm. Require all 24 depth-2 trials to complete, no cap hit/fallback, and legal actions.

## Held-out decision-quality measure

Evaluate both selected actions on 64 identically sampled held-out opponent racks per position, independent of search RNG. For each held-out rack use the exact native one-reply value `score - opponent max score + KLV2(leave)` already used by M-1005. Position regret is the best mean among the six static roots minus the selected action's mean. Primary is paired mean control regret minus candidate regret over 12 position seeds. Use a 20,000-replicate position-seed bootstrap with fixed RNG seed `12402001`, two-sided percentile 95% interval. Report changed roots, action digests, held-out values, and wall/CPU per decision.

## Gates and interpretation

Integrity requires all 12 positions, exact 6×4 completed work, repeated action determinism, legal selected actions, and 64 paired held-out worlds per arm/position. Advance to a new prospective strength preregistration only if the candidate changes at least 2/12 roots, mean regret reduction is at least +0.25 points/view, the bootstrap lower bound is >0, and paired root-wall geomean ratio is <=1.0 with no position ratio >1.5. Any integrity failure or unmet gate is no advance. This is a frozen-position pre-screen only: no playing-strength claim, official seeds, match, production default, or champion promotion.

Persist hashes of source, native extension, lexicon, runner, positions, and preregistration. Do not save racks, boards, move identities, or unseen tiles in results; use opaque position/action hashes and numeric values only. No tuning or rerun on these positions after observing outcomes.
