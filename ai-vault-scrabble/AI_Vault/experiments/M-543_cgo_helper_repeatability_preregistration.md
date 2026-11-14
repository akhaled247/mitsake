# M543 preregistration: non-seed Macondo helper repeatability diagnostic

**Date:** 2026-11-13. **Class:** helper/runtime fault isolation; no seed or playing-strength evaluation.

## Hypothesis

The M542 exit may be transient helper/runtime initialization failure rather than deterministic input or binary incompatibility. The exact cgo helper binary matches M530's successful frozen binary. Five independent launches on one already-opened M539 CGP with the same environment will test whether the helper starts and returns a legal-format play consistently.

## Frozen procedure

Use M539 fixture `seed20269678_game0.cgp`, Macondo v0.13.9 `SIMMING_BOT`, exact M530 cgo helper binary, NWL23, one thread, 3s decision timeout, same fixed action seed, and 20s process timeout. Five calls, each a fresh process, no retries/replacements. Preserve stdout/stderr, exit code, elapsed time, and PLAY line. This is a fixed public fixture only; it does not start or replay any competitive game.

Gate: 5/5 successful exits with a PLAY line. Any failure is retained and stops further calls. This cannot establish why the M542 game-specific call failed; it tests basic helper stability only. Freeze inputs/runtime/runner before calls.
