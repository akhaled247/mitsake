# Session 151 — EX-261 court integration abort and amended seeds

**Date:** 2026-11-03  
**Initiative:** `NWL23-MACONDO-ELITE`  
**State:** Rung 13 remains blocked. EX-261 remains an exploration-only package; no usable game result exists.

## Work completed

- Wired the predictive bingo-threat extension through Rust, the Python bridge, panel/replay controls, and per-game/per-turn diagnostics.
- Added native tests for exact board-legal bingo pattern detection, seven-tile rack size, and blank substitution; added Python court validation coverage.
- Fixed the EX-260 allocator gate so the EX-261 6,000ms `uniform_total` control remains accepted.
- Rust release tests passed **49/49**. The required Python suite passed **485 passed, 1 skipped** before the final opening-prior court correction; the targeted EX-261/EX-260 validation tests passed **3/3** after the allocator fix.
- Release extension was built with `VIRTUAL_ENV=C:\GitHub\scrabble\ai-vault-scrabble\.venv`.

## Aborted panel attempt

The first treatment launch used the initial preregistered screen block starting at `20265266`. The Rust court rejected the opening decision because no observed-play history exists yet and therefore `posterior_racks` was absent. The runner stopped before completing any game and wrote no panel JSON. This is an integration failure, not a strength result. The implementation now accepts the correctly sampled no-history prior and continues using the draw-conditioned posterior after evidence becomes available.

A second launch on `20265321` failed at the same opening decision for a separate court check: inference time had been charged against the 6,000ms configured cap, leaving a lower effective rollout cap that did not compare equal to 6,000ms. The gate now enforces the configured cap at the Python layer and accepts any effective native cap up to 6,000ms. A new opening-prior integration test is being added to catch both conditions before panel work.

For seed hygiene, retire the full treatment screen blocks `20265266–20265270` and `20265321–20265325` as consumed and retire the other initial/amended EX-261 reservations through `20265375` unused. No result-based choice was made. The updated registration and EX-261 preregistration use final fresh blocks beginning at `20265376`; see [`benchmark-seeds.md`](../../../docs/plan/benchmark-seeds.md).

## Next actions

1. Rebuild `maturin develop --release`, run Rust release tests, and rerun the required full Python quality gate after the cap correction and opening-prior regression test.
2. Run the opening-prior integration test in isolation before any panel.
3. Start the final treatment screen on `20265376–20265380` with the exact EX-261 court and `SCRABBLE_ENGINE=rust`.
4. If the treatment screen passes correctness/fidelity and is not crushed, run the registered control screen serially. Replay every completed game with mirrored kwargs.
5. Keep exploration outcomes separate from formal promotion; only a locked EX-182 significant-win confirm clears rung 13.

## Exploration policy reminder

For work after EX-239, use coherent packages, up to 6,000ms per Mitsake decision, up to eight hours per hypothesis, five-game screens capped at two hours each, and paired 20-game exploration confirms capped at four hours total. Keep required tests, quality floors, research provenance, seed registration, and the frozen promotion rule intact.
