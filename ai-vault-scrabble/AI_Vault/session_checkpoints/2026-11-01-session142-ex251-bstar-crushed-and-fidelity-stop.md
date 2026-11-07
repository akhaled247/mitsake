# Session 142 — EX-251 B* PEG crushed screen and fidelity stop

Date: 2026-11-01. Rung 13 remains **BLOCKED**; no ladder advancement.

## Outcome

EX-251 treatment screen `20264816–20264820`: mean spread −59.0 (95% CI −156.1 to +38.1), 1–4, score rate .20, cap-hit .4407, 803.8 s. The treatment is crushed by the preregistered mean-spread gate. It also failed activation/fidelity: 2 B* expansions, 24 bound updates, 0 physical worlds, 0 proof terminations, 0 invalid intervals, and 2 PEG fallbacks. No conditional exploration confirm ran.

Independent control `20264821–20264825`: mean −7.0 (95% CI −102.2 to +88.2), 3–2, score rate .60, cap-hit .5968, 1062.2 s. This is a descriptive, unpaired screen only.

Same-seed timeline replays completed for all games: 122 treatment turns and 121 control turns. Treatment replay signs differed from panel outcomes on seeds 20264816 and 20264818; control signs matched all five games. Replay magnitudes varied, so move observations are diagnostic only. Details are in [EX-251 results](../experiments/EX-251_bstar_peg_results.md).

## Verification and provenance

- Rust release build via maturin succeeded with `VIRTUAL_ENV=ai-vault-scrabble/.venv`.
- Rust release tests: 31 passed, including the exhaustive finite-world B* fixture.
- Full Rust-mode pytest after implementation: 467 passed, 1 skipped in 506.94 s.
- Panel JSON revision: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the tree was dirty and the revision does not include uncommitted EX-251 changes. No commits made.
- Treatment panel JSON: `experiments/bench-external/EX-251_treatment_screen_20264816_5games.json`.
- Control panel JSON: `experiments/bench-external/EX-251_control_screen_20264821_5games.json`.
- Timelines: `experiments/traces/EX-251_treatment_replay.jsonl`, `experiments/traces/EX-251_control_replay.jsonl`.

## Seed disposition and next work

Screen seeds `20264816–20264825` are consumed. Conditional confirms `20264826–20264845` and guardrail `20264846–20264850` did not run and remain unavailable for recycling. Rung 13 is not cleared. M-266 is closed. M-267 surveys and preregisters EX-252 to share a bag-aware transposition table across exact one-bag PEG worlds; its fresh blocks `20264851–20264885` were registered before preregistration and code. Keep the post-EX-239 exploration policy and frozen EX-182 formal promotion bar.
