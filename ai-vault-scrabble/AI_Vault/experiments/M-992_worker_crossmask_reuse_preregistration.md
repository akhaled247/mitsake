# M-992 preregistration: reuse per-worker depth-two cross-mask storage

**Question.** Does keeping the packed cross-mask vector in per-worker scratch across parallel legacy depth-two trials reduce complete decision time without changing results?

**Mechanism.** The existing `parallel_legacy_trial_value` copies root masks for each trial and `pack_cross_masks` allocates a replacement vector after board-changing plies. The treatment introduces `pack_cross_masks_into` and retains one vector per worker. Trial sampling, move generation order, allocation schedule, and evaluation remain unchanged. This is a distinct storage-lifetime optimization; it does not alter M-990 word lookup or M-991 legality scoring.

**Provenance.** Local implementation observation in `mitsake/scrabble_native/src/search.rs` (`parallel_legacy_trial_value`, `run_parallel_legacy_jobs`) and `mitsake/scrabble_native/src/board.rs` (`pack_cross_masks`). No third-party source is copied.

**Correctness gate.** Reused packed masks must equal fresh `pack_cross_masks` output over empty and occupied boards; existing parallel/serial fixed-world parity tests covering this path must pass. If parity fails, stop and remove only M-992 hunks.

**Performance screen.** Before rebuilding the native extension, capture control from the currently installed extension. Then rebuild the candidate and run the same three deterministic local decision fixtures from `scripts/profile_search_three_positions.py` with `rollout_depth=2`, `candidates=12`, `trials=8`, `candidate_pool=equity_score_union`, fixed seed 0, and 8 alternating measurements per fixture. Primary: paired median complete decision-wall treatment/control ratio across the three fixtures. Screen passes only if ratio <=0.95 and the candidate's pooled p90 is no more than 5% slower. Also require identical selected notation on each fixture and complete-work counters. This is a local diagnostic, not a full game-time or strength result; no matches, Macondo, or official seeds.

**Decision.** On any correctness mismatch, missing work/metric, or failed performance gate, remove only M-992 source hunks and record the exact reason. If it passes, retain as an opt-in/local candidate for later route selection; do not change defaults or make a strength claim. No commit or full-suite run is authorized by this diagnostic.

