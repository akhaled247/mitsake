# M948: shared-public-state ranking and reply-risk diagnostic

All 20 fresh NWL23/WESPA positions passed integrity. For each position, legal roots were enumerated exhaustively, the production 12×8 search support was mapped back to legal moves, and the deduplicated union of production, static-equity-top-12, and score-top-12 moves was evaluated on 48 shared hidden-rack worlds. Twenty-four worlds selected a reference candidate; the independent 24-world holdout scored it. The actual hidden opponent racks were not used.

## Findings

- Holdout utility gap, discovery-selected union candidate minus production choice: **+1.73 points/decision**, paired-seed 95% CI **[−1.48, +4.94]**.
- Gap versus static-equity rank 1: **+0.48** (95% CI **[−2.03, +3.00]**); versus score rank 1: **+1.41** (95% CI **[−1.77, +4.59]**).
- The discovery-selected candidate was in production support in **20/20** positions (Wilson 95% CI **[0.839, 1.000]**). Median legal-move count was 346, median production support size 14, and median static-equity rank of Mitsake's choice was 1.
- Production choices had a mean max-score reply cost **0.39 points higher** than the discovery-selected candidates on holdout worlds (95% CI **[−1.02, +1.81]**).

The intervals cross zero. This does not identify a general candidate-generation or ranking improvement, and the values come from Mitsake's own two-ply evaluator rather than match outcomes. It is a diagnostic, not strength evidence or promotion.

## One position to inspect

In seed 9481016, Mitsake selected `I4 MOSQUE 32` (static-equity rank 2). `E7 QUERN 28` ranked first on static equity and was also in production support. The 24-world discovery values were 12.9 for MOSQUE and 37.7 for QUERN; on the independent holdout they were 29.1 and 48.4. Mean opponent max-score reply was 39.8 after MOSQUE versus 30.4 after QUERN. This is a concrete example of the reply-risk model preferring the lower-scoring placement, but it is one position and does not establish a systematic policy error.

## Integrity note

The first analysis invocation stopped at a source-hash integrity check before producing metrics because the checker compared the runner's four logged files against every file in the larger frozen manifest. It deserialized the raw JSON for integrity checking but exited before computing or displaying outcome summaries. The comparison was corrected to validate the four logged files against their corresponding frozen entries; the complete panel then passed. The raw position values were not manually inspected or used for tuning before the corrected integrity pass. `analysis_amendment.json` records this checker correction.

Artifacts: preregistration, source freeze, public position panel, raw evaluator output, analysis, and the reproducible runner/analyzer are stored in this directory and under `mitsake/scripts/m948_*.py`.
