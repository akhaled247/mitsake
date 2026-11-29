# Continuation checkpoint: M822 closed; M823 preregistered

## Current research state

- Current champion and production defaults are unchanged. M794 remains the latest full competitive panel and did not clear advancement. M796 prohibits another full competitive panel on this host until the safe execution environment is resolved. M815 cloud/NWL23 rights boundary remains.
- M822 is complete and falsified its registered directional action-agreement gate: conservation-on and conservation-off both matched local pinned Macondo SIMMING 6/8, median depth 6/6, fallbacks 0/0. All eight root actions were identical.
- Post-run diagnosis found that each of the eight opponent root racks had zero stuck face score. Treatment cost was higher (geometric paired process CPU 1.468; wall 1.475). This is a local eight-position diagnostic, not a general strength result.
- M822 release build, two focused native helper tests, 10 focused Python tests, preflight, and eight legal arm/reference outcomes passed. See `experiments/M-822_disposition.md` and `external_runs/M822/`.

## Active preregistered work

M823 is preregistered in `experiments/M-823_cross_set_stuck_scan_preregistration.md`. It will preserve M822 full opponent-rack move generation as control and test an independent cross-mask early exit that can prove zero stuck fraction when every positive-score rack face has a legal single-tile placement; otherwise it falls back to exact full-rack generation. Its gates are exact fraction parity, geometric paired process-CPU ratio <=0.90, no median-depth loss, and no fallback increase on eight fresh local positions.

## Exact next steps

1. Implement `bagless_horizon_conservation_fast_scan`, false by default and accepted only with the M822 conservation flag on width24/one-worker frozen bagless route.
2. Add Rust fixtures comparing optimized fraction with exhaustive full-rack legal-placement coverage, especially when a tile is playable only in a multi-tile word. Verify zero-score and cache parity.
3. Rebuild release with `mitsake/.venv/Scripts/python.exe -m maturin develop --release`; run focused Rust/Python tests and `scripts/m823_cross_set_stuck_scan.py --preflight`.
4. Execute the preregistered fresh cohort once from `mitsake/`; do not reuse M822/M816/M819/M821 states. Inspect every artifact and manifest hash.
5. If the optimization is exact and passes its CPU gate, retain it as default-off and preregister a separate fair competitive confirmation only after M796/M815 boundaries are resolved. Otherwise archive the failure and select a new algorithmic hypothesis.

## Reproduction and restrictions

M822 reproduction: from `mitsake/`, run `scripts/m822_conservation_leaf_screen.py --preflight`, then `scripts/m822_conservation_leaf_screen.py` once. Its seed block is consumed and the cohort must not be reused for confirmation.

Do not commit, push, promote, alter champion/defaults, launch a full-game panel on this host, or upload lexicon/derived assets to Colab. Preserve existing unrelated dirty work. User requests no routine chat updates; report only major milestones.
