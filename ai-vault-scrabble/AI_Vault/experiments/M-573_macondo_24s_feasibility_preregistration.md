# M573 preregistration: bounded Macondo endgame completion feasibility

**Date:** 2026-11-13. **Class:** opponent/runtime feasibility only; no strength or action-policy inference.

## Question and hypothesis

Does raising the pinned Macondo v0.13.9 SIMMING_BOT helper's hard decision-context cap from 12 seconds to 24 seconds permit a fresh ten-game diagnostic cohort to finish without the recurring empty-principal-variation endgame panic?

The mechanism is bounded: `macondo_client.macondo_bot_play` sets `MACONDO_BOT_TIMEOUT_SEC` and its subprocess timeout from `MACONDO_CGP_BOT_TIMEOUT_SIM`; the helper derives its request context from the game clock and caps it by this value. Doubling that cap should reduce deadline interruption in hard endgames, while potentially increasing runtime. Completion of ten games would establish only feasibility for this small sample; it would not establish a low panic rate or equal-compute playing strength.

## Frozen procedure

- Ten fresh NWL23 games on seeds 20269978-20269987. This probe is independent of and not pooled with M571 or previous cohorts.
- Same v0.13.9 cgo-1p2 helper, Macondo data, lexicon, one-thread setting, deterministic helper master seed, Mitsake EX-182 panel settings, and telemetry schema as M571. Change only `MACONDO_CGP_BOT_TIMEOUT_SIM` from 12 to 24 seconds. The helper's outer process timeout is therefore also 24 seconds.
- No retries or replacement seeds. Stop at the first helper failure/panic or after 3,600 seconds. Preserve stdout/stderr, panel output if written, partial turn stream, and a supervisor record.
- Do not inspect or report game spreads as strength outcomes. No policy replay, action likelihood, or posterior metric is computed.

## Decision rule and falsification

- **Feasible for the next bounded stage:** all ten games terminate legally within 3,600 seconds, with zero helper failures, Macondo panics, truncated games, or Mitsake deadline overruns.
- **Feasibility hypothesis fails:** any registered integrity failure or failure to finish all ten games within the cap. Retire the full seed block; do not retry or replace seeds.
- Passing is not an assurance of safety for a larger cohort. Before any 40-game action-support panel, estimate runtime and preserve the same 24-second opponent cap, or choose a separately scoped stable opponent. A strength comparison would require a separately preregistered compute-matched protocol.

## Confounders and limits

Endgame difficulty is position-dependent; ten games have little power to bound a rare panic probability. The increased opponent clock changes its available computation and may change its selected moves. Therefore this is strictly a collection-feasibility probe, not comparable playing-strength evidence and not a continuation of M571's action-support sample. Any timeout fix in the helper, opponent code, or game policy invalidates this preregistration.

## Reproduction

Use `mitsake/scripts/ex043_macondo_panel.py` with M571's frozen court arguments, base seed `20269978`, ten games, `--experiment-id M-573`, and output paths under `ai-vault-scrabble/AI_Vault/experiments/`. Set `MACONDO_CGP_BOT_EXE=.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, `MACONDO_CGP_BOT_TIMEOUT_SIM=24`, `MACONDO_BOT_SIM_THREADS=1`, the pinned NWL23 lexicon/data settings, and the frozen helper master seed recorded in the M573 implementation freeze. No source or executable changes.
