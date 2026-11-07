# M-280 survey — live panel move and reply telemetry

**Date:** 2026-11-04  
**Route:** EX-262 replay/live mean absolute spread divergence was 73.00 points/game for treatment and 65.05 for control; the replay outcome sign also disagreed with live outcomes in 5/20 and 3/20 games. Replay-only loss attribution is not reliable enough to calibrate a move-risk term.

## Evidence and prior art

- The local [external benchmark protocol](../../../docs/plan/bench-external-protocol.md) stores game-level scores and search aggregates. The current EX-043 runner does not persist the actual turn sequence, chosen Macondo reply, or the public board transition for each turn.
- The EX-262 preregistration required same-seed replay and its result artifact now shows large live/replay divergence. A replay is a new search process subject to clock variance; it is not a trace of the live panel decision.
- OpenSpiel represents game interaction as trajectories of observations, actions, and rewards/transitions, including for partially observable games. The transfer here is a panel-side event stream with explicit player/action/score/observation boundaries; only public board state is recorded, and hidden opponent racks are excluded. See [OpenSpiel overview](https://openspiel.readthedocs.io/en/latest/intro.html) and [state rewards API](https://openspiel.readthedocs.io/en/stable/api_reference/state_rewards.html).

## Package decision

Implement optional telemetry at the game transition boundary, after the chosen move is applied. Record one event per actual turn, including panel seed/game/turn, acting seat and agent, move kind and notation, actual points scored, score/spread before and after, bag/rack counts, and public board encoding before and after. Record per-decision elapsed time. Never record opponent rack identities or hidden bag order. Logging must be opt-in and must not affect move choice, random draws, or the official search kwargs.

EX-263 is a data-quality screen on the frozen EX-182 court, not a strength test. Its primary outcome is telemetry completeness and alignment across all five games. Audit actual opponent replies, reply scores, swing size, and lead flips only after the event stream passes integrity checks. Only that live data can justify the next candidate-level risk hypothesis.

No upstream code is copied. OpenSpiel is cited for event/trajectory structure, not used as a runtime dependency.
