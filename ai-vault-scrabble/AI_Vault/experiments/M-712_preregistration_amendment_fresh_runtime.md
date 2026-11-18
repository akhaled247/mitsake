# M712 amendment 01: fresh seeds and venv-bound launch

**Date:** 2026-11-17. Issued before seed reservation or invocation. This amendment repairs only the documented M631 confirmation launch failure and moves the unplayed confirmation to fresh seeds.

The original M631 confirmation freeze named a global Windows Python launcher. Its incompatible native extension lacked two required exports, so arm A stopped before a game and arm B did not launch. The old confirmation block 20270793-20270802 is retired under the failure rule and will not be retried.

M712 uses fresh seeds 20296618-20296627, retains the exact ten-pair design, court, treatment, endpoint, thresholds, four-hour combined cap, and compute-match gate, and invokes `mitsake/.venv/Scripts/python.exe` explicitly. Before seed use, the freeze and collector must verify that (a) `sys.executable` resolves to that venv, (b) `scrabble_native` loads from that venv, and (c) `last_depth2_root_movegen_ms` and `last_depth2_cvar_diagnostics` are present. The collector must check the frozen source hashes and loaded extension hash before writing a manifest or starting Macondo.

This amendment does not reinterpret the M631 screen, change the M631/M630 objective, or authorize any old-seed reuse. If fresh Tier 1 or the fresh panel fails, retire M712's entire launched block with no replacement under this registration.
