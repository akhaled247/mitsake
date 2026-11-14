# M473: Default-thread seeded Macondo repeatability

## Hypothesis

The state-derived helper seed validated in M472 also makes identical `SIMMING_BOT` requests repeatable under Macondo's default simulation thread count (`max(1, runtime.NumCPU())`), which is the opponent configuration needed for a competitive panel. Macondo source derives a separate deterministic RNG stream for each simulation thread from the seeded game and thread index.

## Frozen procedure

Use one deterministic NWL23 opening CGP generated from diagnostic seed `20268142`. Pin the seeded helper binary, 32-byte master seed `4d34373200000000000000000000000000000000000000000000000000000000`, 64-hex per-CGP seed derivation, Macondo v0.13.8 data, and two-second helper timeout. Leave `MACONDO_BOT_SIM_THREADS` unset so Macondo chooses its default thread count; record Python's CPU count and helper binary metadata. Invoke `SIMMING_BOT` three times on the identical CGP and derived seed.

## Gate

Pass requires three successful calls within timeout, identical derived seeds, and identical normalized plays. Any output difference, timeout, or helper error means the default-thread/time-limited opponent is not reproducible under this protocol. Maximum total runtime is 90 seconds; no retries or replacements. This is a protocol-only test, not a game or strength evaluation.

## Provenance

Seed 20268142 is diagnostic-only, not for strength. Freeze the runner, Python seeding/path code, helper source and binary, Macondo data, and lexicon before calls. Reproduction uses `mitsake/scripts/m473_parallel_seeded_repro.py` with the frozen binary and Macondo directory. M472 established only single-thread repeatability; do not assume M473 will pass.
