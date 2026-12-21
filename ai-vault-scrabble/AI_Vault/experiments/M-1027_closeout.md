# M-1027 closeout — opponent rack inference diagnostic

**CLOSED / DIAGNOSTIC GATES_FAILED (G4) / NO ENGINE CHANGE** (2026-12-13)

## Verdict

No genuinely **new** opt-in mechanism was cleared for an M-1027 treatment screen. Existing play-conditioned posteriors (`draw_conditioned_observed_play`, softmax / SMC variants) are implemented and largely closed on prior Macondo/predictive routes; sampling tricks (M-1004/M-1005/M-974) are out of scope. Production posteriors **skip opponent exchange turns** entirely (`opponent_belief.py`).

## Diagnostic metrics (fixtures **102710007–102710117**)

| Metric | Value |
| --- | --- |
| Last opponent transition = play | **12/12** |
| Opponent exchange in 4-ply warmup | **0/12** (prereg gate G4 **fail**) |
| Offline `draw_conditioned` posterior updated | **12/12** |
| Root action uniform vs draw-conditioned (belief-wired) | **11/12** match, **1/12** change |
| Held-out regret ordering flip when actions differ | **1/12** |
| Total diagnostic wall | **~188 s** |

**Belief wiring:** `SearchAgent.choose` on a frozen fixture does **not** populate `_belief_previous_*`; draw-conditioned search fell back until the runner injected last `(own_view, own_move)`.

Changed position: **102710067** (reference arm posterior **128** particles, cap_hit treatment).

## Artifacts

- Prereg: `M-1027_opponent_rack_inference_diagnostic_preregistration.md`
- Selection: `M-1027_source_selection_analysis.md`
- Results: `M-1027_diagnostic.json`, `M-1027_diagnostic.md`
- Runner: `mitsake/scripts/m1027_opponent_rack_inference_diagnostic.py`
- Tests: `mitsake/tests/test_m1027_opponent_rack_inference_diagnostic.py` (**4** pass)

No Macondo / official seeds (**next unused 20301475** unchanged). No commit / champion default.

## Plain language summary

We looked for a **new** way to infer the opponent’s hidden rack from their plays and exchanges that isn’t already in the tree (partial CRN, antithetic draws, draw-conditioned play inference, etc.). There isn’t one ready to screen: play-based models exist but are old; **exchanges are never used for inference**. A seedless diagnostic on 12 midgame positions showed draw-conditioned inference can shift the root move in **one** of twelve cases when belief state is wired correctly, but **no opponent exchanged** in the short greedy warm-up, so the proposed exchange model could not be validated here.

## What you should do next

**M-1028:** Prospectively prereg `exchange_count_observed_play_posterior` (softmax likelihood of observed exchange **count** on opponent exchange turns) with an **amended fixture protocol** that guarantees at least one exchange turn (e.g. longer warm-up or exchange-enriched seed selection). Re-use the M-10xx **12×64 @ 6000 ms** local court and belief wiring. **20301475** remains reserved for external panels only.