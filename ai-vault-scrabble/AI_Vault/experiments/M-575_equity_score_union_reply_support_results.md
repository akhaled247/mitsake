# M575 results: equity/score union reply-support replication

**Disposition:** Registered integrity gate failed. The action-support analyzer was not run; the hypothesis remains untested by this cohort.

## Collection and integrity

All 40 fresh games on seeds 20269998-20270037 terminated in 1,978.65 seconds. The panel has 964 contiguous turn rows, zero truncated games, and all 43 frozen implementation hashes match. The Macondo helper had no recorded panic/failure and no measured decision over its 24-second cap.

The preregistered Mitsake timing gate failed: 2 of 478 search decisions exceeded 1,200 ms; maximum was 1,286.336 ms. This violates the zero-overrun requirement. The trace contains 435 Macondo non-settlement play rows, but the legal move/rack replay and coverage threshold are not reported because the frozen analysis gate was not met. No action coverage, softmax mass, spread, or playing-strength metric was computed or interpreted. All 40 seeds are spent; no replacement or partial-cohort analysis.

## Timing-only failure diagnosis

Both overruns occurred in game index 3, seed 20270001: one opening decision at 1,201.736 ms and one early/midgame decision at 1,286.336 ms with 41 tiles on the board and 45 in the bag. The latter's native search call was 1,262.598 ms; root move generation was 2.258 ms, and the engine recorded no cooperative movegen interruption. At the game level, all 11 search decisions hit the 1,200 ms depth-2 cap; the game recorded two overrun events totaling 87.924 ms, maximum 86.267 ms.

This localizes the material exception to work inside the native search call, after root generation. The exact inner operation is not identified: the current cohort did not enable per-stage timing, and its rack telemetry was deliberately limited to Macondo's post-choice rack. Do not attribute the overrun specifically to reply move generation without a targeted trace. M574's 0/121 result was too small to establish zero risk; M575 shows the 300 ms reserve does not guarantee the strict all-decisions gate.

## Scientific interpretation

The union-support hypothesis is neither supported nor falsified. M575's failure is an evaluation-integrity result, not a negative algorithm result. Do not retune the support candidate or inspect the action-support values from these traces. Next, use a preregistered timing diagnostic with instrumented native stages and legal fixed states to identify the long native unit; compare cooperative interruption or another mechanism only after confirming where the 86 ms overrun is spent. Keep the 1,200 ms gate unchanged.

## Artifacts and reproduction

- Preregistration: `M-575_equity_score_union_reply_support_preregistration.md`.
- Implementation/analyzer freezes: `M-575_implementation_freeze.json`, `M-575_analysis_freeze.json`.
- Collection audit and supervisor: `M-575_collection_integrity_audit.json`, `M-575_supervisor.json`.
- Raw panel/turn stream/log: `M-575_panel.json`, `M-575_panel.jsonl`, `M-575_panel.log`.
- Adapted analyzer was syntax-checked but not run: `mitsake/scripts/m575_equity_score_union_reply_support.py`.
