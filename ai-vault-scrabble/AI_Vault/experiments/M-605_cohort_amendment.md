# M605 cohort amendment (pre-corrected collection)

The preregistered seed block 20270333–20270372 is retired because the first collector invocation omitted `--macondo-dir` and used the EX-043 default Macondo v0.13.8 path. The partial data and full mismatch audit are preserved in `M-605_invalid_collection_audit.json`; none of those rows or outcomes are used.

The confirmatory predictive mechanism cohort is moved, before a valid run, to the fresh seeds 20270373–20270412 (reservation: `M-605_seed_reservation.md`). All other preregistered criteria remain unchanged: 40 NWL23 games, same first-eligible-state selector, T4/64-particle control and one-proposal resample-move treatment, 500 ms inference caps, uniform reference, action-support and runtime gates, target-action likelihood only after prediction freeze, and no strength or default inference.

Correct collection must explicitly set `--macondo-dir ..\.tools\macondo-v0.13.9` from `mitsake/`, `MACONDO_CGP_BOT_EXE=.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, `MACONDO_CGP_BOT_TIMEOUT_SIM=12`, `MACONDO_BOT_SIM_THREADS=1`, and the pinned M569 master seed and ONNX Runtime path. Freeze the exact executable/data hashes and environment before launch. Stop if any identity check fails.
