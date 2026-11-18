# M650 Tier-1 finite-style posterior preflight

**Date:** 2026-11-15. **Status:** exact primitive and tiny-draw checks passed; full persistent rack/style integration not yet tested. **No Macondo seeds reserved or consumed.**

The preregistered preflight implemented an opt-in pure log-space updater for a finite opponent-style posterior. It leaves all engine defaults and gameplay paths unchanged. Tests compare sequential posterior/evidence updates to brute-force style-sequence enumeration; exercise zero-support styles and probabilities below direct floating-point probability range; and verify a tiny physical-tile draw distribution, the conditional event mass for a required played tile, the follow-up known draw, and tile-count conservation.

All **5 focused tests passed**. The two-style sequence posterior and cumulative evidence agree with direct enumeration within 1e-12; a style with zero action support is removed without NaNs; all-style zero support is an explicit error; log-space probabilities around exp(-1000) remain normalized; the tiny bag's draw mass sums to 1, and conditional refill event masses match exact hypergeometric enumeration.

This is only a math/transition-component result. The style weights are not yet carried through `PersistentRackState`, the likelihood has not been coupled to real Scrabble action/rack trajectories, and there is no rack-prediction or playing-strength evidence. Do not reserve external seeds until the opt-in persistent-filter integration passes a separate exact joint-trajectory oracle and runtime gate. Next Macondo seed remains **20271228**.

## Reproduction

Run from the repository root: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_style_belief.py -q`. Input hashes and runtime are in `M-650_tier1_freeze.json`.
