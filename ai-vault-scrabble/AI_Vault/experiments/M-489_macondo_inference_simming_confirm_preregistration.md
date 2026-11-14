# M489 — fresh-seed characterization vs Macondo inference-simming

**Registered before M489 collection.** Conditional exploration follow-up to M488's integrity-passing, non-crushed screen. Not the official Macondo v0.13.8 ladder or promotion court.

## Question and hypothesis

Does EX-182 Mitsake have a reproducible advantage or disadvantage against Macondo v0.13.9 `SIMMING_INFER_BOT` when each agent receives approximately 1.2 seconds per decision? M488's five-game mean was +14.2, with a wide interval. The original mechanism prediction (inference-aware search would yield negative Mitsake spread) remains unresolved; the M489 primary purpose is an independent estimate, not threshold tuning.

## Frozen comparison

- **Mitsake:** exactly M488's EX-182 Rust court: 12 candidates, eight requested depth-2 trials, 1,200 ms rollout cap, `equity_score_union`, max-score reply, legacy transition/utility, uniform opponent-rack model/allocation, spread objective, exact endgame threshold 6, score-sacrifice guard enabled.
- **Opponent:** Macondo v0.13.9 (`8a2a24b`), NWL23 `SIMMING_INFER_BOT`, one simulation thread, seeded CGP helper with explicit 1.2-second `BestPlay` context and 15-second subprocess safety timeout. Same environment/configuration and wrapper source as M488.
- **Seeds:** twenty fresh starts `20268228-20268247`; harness alternates the starting seat. No seed from M488 is reused.
- **Budget:** 14,400 seconds total, no retries, substitutions, or replacements. Record both agents' per-decision elapsed wall time and full panel wall time.
- **Frozen artifacts:** implementation, native extension, lexicon, Macondo release/data, CGP helper source/binary, timer configuration, collector, and this preregistration in `M-489_implementation_freeze.json`.

## Analysis

- **Primary:** mean Mitsake score spread over 20 games with two-sided 95% t interval (df=19).
- **Frontier advantage classification:** mean >=+8 and interval lower endpoint >0.
- **Frontier disadvantage classification:** mean <=−8 and interval upper endpoint <0.
- Otherwise classify as inconclusive. These labels apply only to this opponent/version and budget; they do not clear an official rung or promote a Mitsake default.
- **Secondary:** game win/draw/loss and score rate; per-game spreads; seat-start means; legal/completion/version/seed checks; per-decision elapsed-time distributions by agent; EX-182 cap-hit fraction.

Any illegal action, missing inference policy, wrong release/model/config/budget, seed mismatch, incomplete game, or cap breach invalidates strength interpretation and retires the full seed block. Do not change the time budget, filters, or outcome criteria after observing results.

## Reproduction

From `mitsake/`, set `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_EXE` to the frozen M488 helper, `MACONDO_DATA_PATH` to `.tools/macondo-v0.13.9/data`, `MACONDO_DEFAULT_LEXICON=NWL23`, `MACONDO_CGP_BOT_TIMEOUT_SIM=15`, `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2`, `MACONDO_BOT_SIM_THREADS=1`, and the same M488 master seed/version metadata. Run the EX043 command from M488 with `--experiment-id M-489 --base-seed 20268228 --games 20 --macondo-opponent macondo-simming-infer`, all search arguments unchanged, and write `M-489_turns.jsonl` and `M-489_results.json`.
