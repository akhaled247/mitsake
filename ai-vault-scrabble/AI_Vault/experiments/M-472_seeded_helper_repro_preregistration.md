# M472: Deterministic Macondo CGP helper reproducibility audit

## Motivation

Post-run M471 audit found its resolver selected the older unseeded CGP helper although the implementation freeze listed a different seeded binary. M471's paired game seeds therefore did not control Macondo's Monte Carlo RNG. Before any new opponent panel, validate the project's seeded helper path and derive a stable helper RNG seed from a frozen master seed and canonical CGP position.

## Hypothesis

The seeded Macondo v0.13.8 helper, when given `MACONDO_BOT_SEED = SHA256(domain || master_seed || canonical_CGP)`, returns the same `SIMMING_BOT` play on repeated identical CGP requests in this runtime. The helper seed and executable override can be threaded through the existing Python client without changing default behavior when the opt-in environment is absent.

## Procedure

- Reserve diagnostic-only game seed `20268141`; create one deterministic opening-state CGP from NWL23.
- Freeze a 32-byte master seed `4d34373200000000000000000000000000000000000000000000000000000000` and derive helper seed as SHA-256 over a versioned domain separator, master bytes, and `CGP.strip()` UTF-8 bytes.
- Select the explicitly pinned `.tools/macondo-cgp-bot-seeded.exe` via an opt-in helper-path environment override. Set `MACONDO_BOT_SIM_THREADS=1`, a two-second helper timeout, and invoke `SIMMING_BOT` three times on the exact same CGP and derived seed.
- Record binary hashes, derived seed, repeated outputs, elapsed times, and return codes. Do not use M471 seeds or analyze strength.
- Maximum runtime 90 seconds. No retries or replacements. Any helper failure, timeout, seed mismatch, or output disagreement fails reproducibility feasibility.

## Gate and limits

Pass requires the helper selection to resolve to the frozen seeded executable, all three calls to complete successfully within timeout, all derived seeds to match, and all three normalized plays to be identical. A pass verifies only same-position response repeatability for this binary/settings; it does not prove deterministic game trajectories under concurrent Macondo calls or wall-clock stopping. Before future panels, a separate preregistration must pin the actual helper, master seed, thread count, and per-position derivation. No Macondo match or strength claim is part of M472.

## Artifacts and reproduction

Seed reservation: `M-472_seed_reservation.md`. Freeze runner, helper source, both helper binaries, Macondo v0.13.8 executable/data, client, and lexicon before execution. Reproduction: `SCRABBLE_ENGINE=rust mitsake/.venv/Scripts/python.exe mitsake/scripts/m472_seeded_macondo_repro.py --seed 20268141 --helper .tools/macondo-cgp-bot-seeded.exe --macondo-dir .tools/macondo-v0.13.8 --json-out ai-vault-scrabble/AI_Vault/experiments/M-472_seeded_helper_repro.json`.

