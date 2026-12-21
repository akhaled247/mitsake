# M1125 common-world extra-trial screen closeout

**Decision: NO ADVANCE.** The registered full-game screen completed with integrity, but missed the prospective match-point threshold. Defaults remain unchanged; this is not an external-strength result and does not authorize a strength panel or champion adoption.

## Result

- Eight archived public views, 64 paired worlds per view, 512 paired world sets and 1,024 complete games. The progress file contains exactly one row for every `(view_index, world_index)` pair, all 1,024 games are terminal, and every game has a public action-trace digest.
- Mean paired match-point delta: **+0.02246**; cluster-bootstrap 95% CI **[+0.00195, +0.04980]**. The preregistered minimum was **+0.025**, so the advancement gate fails despite a positive interval lower bound.
- Mean spread delta: **+3.58**; cluster-bootstrap 95% CI **[−1.17, +9.43]**. The preregistered mean nonnegative bar passes.
- Search-wall geometric mean ratio, common-world / independent: **0.8583**, passing the <=1.05 cost bar.
- Charged continuation wall: independent **1,503,303 ms total / 2,936 ms per game mean**; common-world **1,520,913 ms / 2,971 ms per game mean**. The screen used the registered same six-root × four-trial champion continuation for both sides. This descriptive difference is not an advancement criterion.
- Four of eight frozen root actions changed. The frozen action and preregistration SHA-256 values match the registered files. No match seeds were used.

The outcome signal is directionally positive but below the registered minimum, while the spread interval includes zero. Do not retune against these eight clusters or infer broad opponent strength. A future study requires a new prospective registration and fresh independent views before any new sampling.

## Provenance and validation

- Preregistration: `M1125_common_world_extra_trial_screen_preregistration.md` (SHA-256 `84122df39def29912ddbb31181be62f3e00e54fe259617b70c83ae33907e34a3`).
- Frozen actions: `M1125_frozen_actions.json` (SHA-256 `bf236b23079cd1fec4df91a8a523ebd27a96d45903fa0b4cd5fbeadf3148ac58`).
- Aggregate result: `M1125_fullgame_results.json`; paired games and charged decision times: `M1125_fullgame_progress.jsonl`.
- Before the holdout: native release build passed; Rust release suite **177 passed, 0 failed, 4 ignored**; focused Python checks **10 passed**; runner byte-compiled.
- Post-run integrity audit: **512/512 unique paired-world rows**, 64 per view, 1,024/1,024 terminal games, all trace digests present.

The common-world depth-one path remains an uncommitted opt-in research implementation for provenance and possible separately preregistered work. It is not a champion default, integrated strength improvement, or permission to reuse these views.
