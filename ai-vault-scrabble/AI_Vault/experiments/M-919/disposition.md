# M919 disposition: retired before outcome analysis

**Status:** `RETIRED_STOP`; one seed block invoked, zero valid clusters, no outcome analysis, no retries.

Seed 20297711 was invoked once. Its first `serial_depth2` process returned nonzero after one decision because the runner generated a 32-character hexadecimal `MACONDO_BOT_MASTER_SEED`; the Macondo helper requires 64 hexadecimal characters. No opponent helper call occurred, the game did not complete, and the pair failed integrity. Per the registered stop rule, seeds 20297711-20297730 are retired; the other 19 were not invoked. No scores were inspected or analyzed. The raw partial output and stderr are preserved under `M-919/data/20297711/serial_depth2/`.

This is a runner validation defect, not evidence for either engine arm. A future confirmation must use a separate fresh seed block and reject malformed master seeds before any game is launched. See `M-919_seed_reservation.json` and the frozen `M-919/source_freeze.json`.
