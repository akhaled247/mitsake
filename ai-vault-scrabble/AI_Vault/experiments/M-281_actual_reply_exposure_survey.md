# M-281 survey — actual opponent reply exposure

**Date:** 2026-11-04  
**Evidence:** EX-263's telemetry integrity audit passed across five real games. It recorded 58 actual opponent replies; seven scored at least 70 points and fourteen crossed the search-relative lead through zero. This is a pilot signal, not enough data to fit or tune a response model.

## Method decision

Collect a larger live sequence under an explicitly bounded exploration court, then describe reply-score and lead-flip distributions from actual transitions. Do not use replay turns to label live outcomes. Do not fit a reply policy, choose a penalty coefficient, or treat point-spread outcomes as evidence for the telemetry package.

The event stream follows a standard game-trajectory pattern: player/action/transition and intermediate reward are recorded at each step while preserving the imperfect-information boundary. OpenSpiel documents game trajectories through observations, actions, and rewards/transitions and supports imperfect-information games ([overview](https://openspiel.readthedocs.io/en/latest/intro.html), [state rewards API](https://openspiel.readthedocs.io/en/stable/api_reference/state_rewards.html)). Mitsake's panel events record only public board state and actual moves; hidden racks and bag order stay out.

## Next package

EX-264 is a 20-game observational panel using validated EX-263 telemetry, `equity_score_union`, and the owner-approved 6,000 ms / 48-trial exploration budget. Its purpose is to estimate actual reply exposure with a larger sample so M-282 can decide whether a separate candidate-level risk experiment has a defensible signal. The 20 games are not a confirm for rung strength and do not alter the frozen EX-182 promotion criterion.
