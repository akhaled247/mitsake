# M617 results: exact strategy-fusion fixture

**Date:** 2026-11-14. **Disposition:** preregistered mechanism confirmed in the abstract finite fixture only. No Scrabble-level or playing-strength inference; no engine/default/champion changes.

The exact enumeration matched the hand calculation. Per-determinization maximization gave root X value 1 and selected it over SAFE=3/4. A single action constrained to the shared information set gave X value 1/2 and selected SAFE=3/4. Hidden-state action values were A=(1,0), B=(0,1), each with prior 1/2. The gap is the predicted strategy-fusion effect: the clairvoyant evaluator selects A in state 0 and B in state 1 even though the actor cannot observe which state holds.

This is a toy finite decision problem, not a legal Scrabble position. It validates the mathematical counterexample but does not show that Mitsake's current two-ply search makes this error, nor that information-set search improves competitive play. Next, build a legal Scrabble pre-endgame mapping and audit whether Mitsake's current horizon reaches the hidden-state-dependent later choice. If not, treat this as a design constraint for any deeper-search proposal rather than a current-engine weakness. Require exact state/action legality and independent reference values before any implementation or strength test.

## Reproduction and artifacts

- Preregistration: `M-617_strategy_fusion_fixture_preregistration.md`.
- Script: `mitsake/scripts/m617_strategy_fusion_fixture.py`.
- Command: `python mitsake/scripts/m617_strategy_fusion_fixture.py`.
- Output: clairvoyant X=1; information-set X=1/2; SAFE=3/4; mechanism PASS.
- External source transfer: `M-616_post_disposition_research_slate.md` and RESEARCH_INDEX R-66.
