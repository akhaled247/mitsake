# M506 preregistration: isolate move order from initial rack assignment

## Question and hypotheses

M505 confirmed a +26.66-point start-minus-second contrast, but its seat swap also changed which initial rack went to each engine. M506 holds each engine's starting rack fixed across the pair while reversing which engine moves first.

Primary hypothesis: first-move order itself gives Mitsake a positive spread change when initial racks are held fixed by agent. This estimates the move-order component under this engine/opponent configuration, not general strength.

Secondary decomposition: compare M505's joint seat-assignment estimate (+26.66, SE 11.091) with M506's rack-held-fixed move-order estimate. Define the rack-assignment component as M505 estimate minus M506 estimate; calculate an independent-samples Welch interval using the preregistered M505 standard error and M506 standard error. This is descriptive decomposition; do not pool raw games across cohorts.

## Frozen sample and execution

- 200 fresh seed pairs, 20269378-20269577; 400 games, four sequential segments of 50 pairs / 100 games: 20269378-20269427, 20269428-20269477, 20269478-20269527, 20269528-20269577.
- For each seed, both games start from the same `Game.new(seed)` shuffle and same bag. In game index 0, Mitsake seat 0 receives rack 0 and Macondo seat 1 receives rack 1. In game index 1, reverse seats and swap the seat-indexed racks before play, so Mitsake seat 1 retains rack 0 and Macondo seat 0 retains rack 1. Thus each named agent has the same opening rack in both games; bag order, board, scores, and RNG state remain unchanged.
- Log SHA-256 fingerprints of both agents' initial racks and the ordered remaining bag, not the tile strings. Verify all three fingerprints match within every pair before opening scores.
- Macondo v0.13.9 `FAST_ML_BOT`, NWL23, `macondo-tf`, CPU ONNX Runtime 1.29.1; Mitsake EX-182 as M505. Explicitly bind cgo-1p2 helper, v0.13.9 `MACONDO_DATA_PATH`, `MACONDO_DEFAULT_LEXICON=NWL23`, pinned ONNX DLL/model, 1.2s helper decision cap, one helper simulation thread, and `EX043_OPPONENT_VERSION=v0.13.9+NWL23+macondo-tf+onnxruntime-1.29.1`.
- Four sequential segments, 14,400-second total cap; no retries, seed substitutions, or replacements. If a process ends, continue only untouched registered seeds with separate output files. Retire the block on illegal/incomplete games, fingerprint mismatch, runtime/model/version mismatch, or cap breach.
- Filter runner stdout to sanitized completion counts for every segment; keep outcome summaries closed until all 400 games and pair checks pass.

## Frozen command configuration

Use the M505 EX-182 search settings unchanged: `--macondo-opponent macondo-fast-ml --search-trials 8 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidate-pool equity_score_union --search-reply-eval max_score --search-rollout-utility legacy --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-depth2-allocator uniform --search-depth2-objective spread --search-exact-endgame-tile-threshold 6`. Each segment uses `--games 100 --seat-swap-pairs --preserve-agent-racks`, its registered base seed, and distinct M-506 segment output paths. Keep the explicit v0.13.9 Macondo directory and the environment bindings above. The frozen implementation record contains source and runtime hashes.

Before the four reserved segments, a technical-only paired-game smoke used already-consumed seed 20268578. Its first attempt omitted `MACONDO_DEFAULT_LEXICON` and failed on helper fallback to ENABLE1 before completing a game; no M506 seed was used. The corrected attempt set the NWL23 default, completed both games without truncation, and verified equal agent-rack and ordered-bag fingerprints. The technical smoke's scores are excluded from analysis.

## Primary analysis

For each seed, paired delta is Mitsake spread when it moves first minus its spread when it moves second, with the same two agent racks assigned across the pair. Primary estimate is mean of 200 deltas, paired t95 interval (df=199). Support move-order benefit in this cohort only if the lower endpoint is above zero; otherwise report inconclusive. Report M505-minus-M506 rack component with Welch interval, pair-average spread, per-seat means, W/D/L, runtime, and fingerprint audit. No general strength or promotion claim.

## Reproduction

Run EX043 in paired-seat mode with the additional `--preserve-agent-racks` flag and the four base seeds above, using separate M506 segment IDs and output paths. Run the frozen aggregate analyzer only after all segments complete and fingerprints match.
