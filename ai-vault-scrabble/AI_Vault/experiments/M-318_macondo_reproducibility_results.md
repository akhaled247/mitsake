---
title: M-318 Macondo identical-snapshot reproducibility results
agent_load: optional
---

# M-318: Macondo identical-snapshot reproducibility diagnostic

**Outcome:** Confirmed bounded stochastic action selection. Twenty fresh invocations of the pinned `SIMMING_BOT` helper on one byte-identical opening CGP returned four distinct actions. This demonstrates that replaying only Mitsake's game seed and public position does not reproduce Macondo's choice in this setup. It does not measure the effect on full-game score variance or establish that this is the only cause of replay divergence.

## Frozen procedure and result

The diagnostic used a fresh NWL23 game generated with Mitsake seed `3182026`, exported once as a player-0 CGP with the opponent rack hidden, then passed unchanged to 20 serial helper subprocesses. CGP SHA-256: `8e2aae9eb4b660de82e19ac65cf476ac10b47fffedc5490c7af36d231b43800e`. Helper binary SHA-256: `ac5aced7a012e834bdc17396c8f4d0b2846df1798d6605f2a7eaec4883b91264`. All calls completed (1.118-1.222 sec).

| Returned action | Count |
| --- | ---: |
| `8G QI` | 11 |
| `8G QIS` | 4 |
| `8H QI` | 4 |
| `EXCH JQ` | 1 |

Raw call order, CGP, counts, hash, and per-call times are in [the JSON artifact](M-318_identical_snapshot_diagnostic.json). Reproduce from repository root with the project venv:

```powershell
$env:VIRTUAL_ENV = (Resolve-Path ai-vault-scrabble/.venv).Path
$env:PYTHONPATH = (Resolve-Path mitsake).Path
$env:SCRABBLE_ENGINE = 'rust'
ai-vault-scrabble/.venv/Scripts/python.exe mitsake/scripts/m318_macondo_reproducibility.py --calls 20 --timeout 20 --json-out ai-vault-scrabble/AI_Vault/experiments/M-318_identical_snapshot_diagnostic.json
```

## Mechanism and limits

Source audit of the pinned Macondo v0.13.8 (`14c080b57608`) helper path found `cgp.ParseCGP` reconstructs the state via `game.NewFromSnapshot` without a `SeedBag` call. Macondo bot utilities call process-global `frand.Float64`; bag draws can use `frand.Intn`. The simming implementation has an existing seeded path: `Simmer.makeRNGs` derives per-thread streams from `Game.Seed()` when nonzero, routing simulation shuffles, bag draws, and per-thread rollouts through those streams. However, the `SIMMING_BOT` decision's weighted final move selection calls process-global `frand.Float64`; bot filters and stochastic turnplayer utilities also call it. Calling `SeedBag` may make rollouts repeatable while leaving final policy selection stochastic. The helper starts a fresh process on every opponent turn. `Game.SeedBag` would seed the game bag stream, but does not seed the other process-global `frand` calls. The open-source `frand` pool is initialized from cryptographic entropy, explaining why each new helper process can select a different action while preserving a stochastic policy.

This small opening fixture verifies action variability but cannot distinguish which specific random consumer changed the selected move, estimate across-position entropy, or quantify replay/game-level score impact. The result supports treating replay reruns as separate stochastic games, not as panel validation.

## Decision and next experiment

Do not change the frozen Macondo opponent, helper, promotion court, or historical panel interpretation based on this diagnostic. The next useful bounded experiment is to audit the remaining global random call sites and determine whether RNG injection can cover final move sampling and filters as well as the seeded Simmer. A seed derived from registered game seed, seat, turn index, and public snapshot can preserve the stochastic policy distribution if all draws remain uniform and streams are separated. Preregister policy-distribution parity and identical-snapshot repeatability before changing the local helper; do not run a new strength panel until both are demonstrated. Do not claim a deterministic evaluation court until same-seed full-game reruns reproduce and the Macondo choice distribution remains compatible.
