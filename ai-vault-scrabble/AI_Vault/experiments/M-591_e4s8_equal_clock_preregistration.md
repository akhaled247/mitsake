# M591 preregistration: corrected E4+S8 equal-clock screen

**Date:** 2026-11-13. **Class:** bounded exploratory playing-strength screen; not a confirmation or promotion test.

## Hypothesis and mechanism

The E4+S8 pool retains the four static-equity leaders while adding high immediate-score actions, with at most 12 roots. M588 established increased coverage of Macondo's observed actions versus E4+S4, not strategic value. At a fixed 1200ms decision cap, distributing search over this pool may improve competitive decisions relative to the existing E12+S12 `equity_score_union`.

## Preregistered comparison

Five paired NWL23 games per arm, same fresh seed block 20270183-20270187; pinned Macondo v0.13.9 SIMMING_BOT, same helper settings, one simulation thread, 24s Macondo cap. Control is `equity_score_union`; treatment is `equity4_score8`. Both use 8 trials, depth 2, 1200ms rollout and total decision caps, 400ms reserve, cooperative movegen, warmup, `max_score` reply evaluation, legacy rollout utility, and unchanged EX-182 endgame settings. Commands and all relevant source/binary hashes are frozen in `M-591_implementation_freeze.json`.

## Outcomes and decision rules

Integrity gate: five terminal games per arm; exact seed coverage; zero truncations, helper failures, illegal actions, or >1200ms Mitsake decisions; immutable input hashes; 3600s max per arm. No retries/replacements; any failure retires the full paired block and prohibits outcome comparison. If both pass, report paired spreads, W/D/L, score rate, runtime, decision times, completed trials and candidate counts descriptively. Five pairs are exploratory only; no significance claim and no promotion. A highly harmful result can motivate rejection; all other results require a new, larger independent confirmation.

## Falsification and limitations

The proposed mechanism is weakened if treatment has no observed advantage and shows no compensating work-efficiency evidence; it is provisionally rejected for this setup if clearly harmful across the paired games. Equal wall time is the resource budget; completed trial counts need not match. This small screen cannot establish general superiority. The M590 block is invalid and excluded; no seed or outcome from it is reused.

## Reproduction

Run the exact control and treatment argument arrays in the freeze sequentially under the frozen environment, with a 3600s per-arm timeout. Set `SCRABBLE_ENGINE=rust`, `EX043_OPPONENT_VERSION=v0.13.9+NWL23.kwg+cgp-bot`, `MACONDO_DEFAULT_LEXICON=NWL23`, the pinned CGP helper path, `MACONDO_CGP_BOT_TIMEOUT_SIM=24`, `MACONDO_BOT_SIM_THREADS=1`, `MACONDO_BOT_MASTER_SEED=db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe`, and the pinned ONNX Runtime library path. Freeze before starting either panel.
