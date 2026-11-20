# M741 disposition: deterministic fixture gate infeasible

**Date:** 2026-11-19. **Primary family:** Compute allocation, sampling, and metareasoning was registered, but the event-keyed coupling mechanism was never evaluated. **Status:** FIXTURE_INFEASIBLE / HYPOTHESIS UNTESTED; infrastructure-only, so it does not advance or reset the substantive-family streak.

## Outcome

Event-key primitive tests passed 10/10 in 0.17 seconds. This validates deterministic key serialization, call-order independence, bounded keyed draws, and keyed shuffle only. It does not validate Scrabble tile marginals, reply-policy distributions, rollout values, covariance, regret, or strength.

The frozen six-trajectory seedless fixture generator processed 192 plies and found five eligible public low-bag roots across bag sizes 1, 2, and 3, below the frozen six-root requirement (two per bag stratum). The collector wrote no root rows because the complete quota failed. It persisted only the failure status, counts, and source hashes. No opponent hidden rack, bag order, legal action values, or exact/Monte Carlo outcomes were retained. No rollout or exact-reference evaluation ran.

Per amendment03, the six fixed deck rotations are exhausted. No seventh rotation, altered offset, random seed, or quota change is permitted. Classify M741 as a fixture-feasibility failure; the event-keyed CRN hypothesis remains untested. No source/Macondo seed or competitive data was used. Champion/defaults and all promotion gates remain unchanged.

## Runner preflight

Two process launches failed before fixture generation because Python's script-by-path import path omitted the engine package. The project venv module invocation then ran the frozen generator to completion and produced the five-root feasibility result. No fixture code or criteria changed after freeze; the two launch failures and corrected command are preserved in the runner preflight artifacts.

## Artifacts

- Preregistration and amendments 01-03: `M-741_event_keyed_rollout_coupling_preregistration.md` and `M-741_preregistration_amendment*.md`.
- Primitive Tier1: `M-741_tier1_validation.json` (10/10; component-only).
- Source freeze: `M-741_implementation_freeze.json` and runner-launch amendments.
- Fixture feasibility: `M-741_deterministic_public_roots.json` (`FAIL_FIXTURE_INFEASIBLE`, 5 eligible, no root rows), plus runner preflight artifacts.
- Event-key code is preserved as an unvalidated research component; do not describe it as a Scrabble sampling improvement.

## Family routing

M740 and M741 both failed before evaluating a decision mechanism, so neither counts as substantive. M739 remains the last substantive experiment: Opponent action/reply policy, streak 1. A new three-family slate selects M742 Search structure, testing a time-bounded public-observation search directly in compute-matched Macondo play rather than relying on the infeasible low-bag exact-root collection route. No M738 roots/events or M739 labels are used.
