# M1263: draw-aware exchange action-value screen

Date: 2026-12-21

## Question

Does evaluating exchange actions by their sampled post-refill rack leave and the opponent's immediate reply improve held-out root value over Mitsake's current 6x4 play choice on real exchange-pressure states?

M1127 found 59 Quackle exchange decisions with bag >=7 in outcome-blind M1126 traces, while Mitsake's static exchange helper triggered on only 23/1,525 of its own eligible plays. This targets Mitsake's own exchange action value; it is not opponent-rack inference. No panel result or game outcome is used.

## Frozen cohort

- Extract every Quackle Toronto exchange decision with bag >=7 from M1126 control and depth2 traces, retaining only states with at least one legal play. Expected count: 59, matching the existing M1127 audit.
- Freeze full public views, observed exchange multiset, trace path/line IDs, and source trace SHA-256 values before any value computation. Stop if the count differs from 59 or source integrity fails.
- No game outcomes, official seeds or Macondo calls.

## Control and treatment

- Control is the current native SearchAgent 6-equity-root x 4-trial decision with score-sacrifice guard, exchanges disabled.
- Treatment may replace that fixed control play with any legal exchange multiset. For each of eight paired decision seeds per state, compare the control action and exchange actions using four common sampled opponent racks. For each opponent rack, sample an exchange replacement draw from the residual bag (after conditioning on that opponent rack); reuse the same replacement draw for exchange actions of the same size. Select an exchange only when its four-world mean `leave_value(kept + replacement draw) - opponent max reply score on the unchanged board` strictly exceeds the control play's mean `play score - opponent max reply score after play + kept-rack leave`.
- The exchange utility uses the existing one-opponent-reply legacy scale. It explicitly models replacement draws and the opponent's turn; it does not model opponent inference or the player's subsequent board-specific play.
- Evaluate both selected actions on 32 fresh held-out joint opponent-rack/replacement-draw worlds per decision seed. Share opponent racks between arms; exchange draws are conditional on the sampled opponent rack.

## Gate and limits

Primary: mean held-out treatment-minus-control value over all 59 contexts and eight paired choice seeds/state. Use a 20,000-resample bootstrap clustered by source game, resampling contexts and paired choice replicates, seed `126303221`. Advance to production-path implementation only if the two-sided 95% interval lower bound is above zero, all 59 states and all planned work complete, and no selected action is illegal. Otherwise reject this exchange-value implementation on this cohort.

Record exchange selection rate, exchange sizes, action-change rate, candidate/control wall and CPU. The screen permits a later implementation and new matched confirmation only; it cannot support a strength claim or a champion/default change. The 59 exchange-conditioned contexts do not estimate false-positive exchange behavior in ordinary non-exchange states.
