# Session 203 - M-369 provenance gate audit

## Finding and change

Adversarial review found the M-369 analyzer verified opponent identity and row-internal seat consistency but did not enforce the exact registered seed block or balanced panel seats. A wrong 40-game cohort could therefore pass those checks and reach position selection. No M-369 data had been collected, so the analyzer and preregistration were corrected before collection.

The frozen pre-analysis gate now requires all 40 panel seeds `20266479-20266518`, exact seed-to-game-index mapping, 20/20 panel seat balance, trace/panel seat agreement, and complete trace coverage. Treatment, control, utility, thresholds, and seed allocation are unchanged. The preregistration hash list and task state were updated before any M-369 data use.

## Verification

- `pytest -q tests/test_m369_provenance.py`: 9 passed, including wrong seed, order, balance, missing game, index mismatch, and seat mismatch rejections.
- Python compilation for the analyzer and test module passed.
- An integration preflight passed on an in-memory seed/index/experiment-ID relabel of the prior panel/trace, stopping immediately after `_validate_collection` returned (40 trace games, 484 opponent rows, nine eligible-row formats). This was used only to exercise input validation; no old positions entered candidate evaluation or result selection, and no output artifact was written.
- `cargo fmt --check` passed; native source and binding hashes remain unchanged.
- Analyzer SHA-256: `d9f16229fbb7051e39a60d2cc2665f35010ac9a01b408aa2b66166df8c688f52`.
- Provenance test SHA-256: `ce2844eaa64b50d0b4e861cd8787ff1ee375f677b4f0a8d8c8b8e2131d6ac427`.
- Fresh M-369 panel/trace outputs remain absent; seeds `20266479-20266518` are unused.
- `git diff --check` passed for the changed analyzer, test, and preregistration.
- Follow-up audit of M-310's `load_source` confirmed it validates row-by-row seat/agent identity, turn alternation, terminal event, terminal scores/spread against each panel game, and reports exclusions for missing panel traces. Requiring both agents to have a row in every trace would be unnecessarily strict for a legally terminal one-turn game; no extra guard was added.

## Continuation

The next experiment remains the complete registered M-369 serial collection against M-357 `macondo-simming`, then M-310, then the updated frozen analyzer. Do not use M-367/M-368 positions for candidate tuning or selection. Keep champion, defaults, EX-182, and sealed M-301 unchanged.

At the 2026-11-08 08:24 UTC check, about 73 minutes remained before the eight-hour M-369 effort cap recorded as 09:37 UTC / 03:37 America/Chicago. Prior M-368 serial collection took about 2 hours 26 minutes, so M-369 was not started and its seed block was preserved for a window that can complete the registered cohort.
