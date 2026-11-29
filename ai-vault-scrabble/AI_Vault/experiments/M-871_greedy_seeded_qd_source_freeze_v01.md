# M871 source freeze v01

**Frozen:** 2026-11-22, before focused tests/game execution. Exact implementation, tests, imported engine closure, preregistration, and local NWL23 wordlist are hashed below. Any mismatch stops this freeze.

## Hypothesis and boundary

See `M-871_greedy_seeded_qd_source_preregistration.md`. Exact Greedy is evaluated on 64 fresh bootstrap games. Eight frozen structural programs preserve Greedy above public bag thresholds and use alternate late-phase ranking below. Descriptor elites use Jeffreys posterior mean hit-rate; Greedy remains a protected parent. A new held-out archive policy mixture is compared to same-seed Greedy. At most nine descriptor cells exist; gate is >=3 treatment parity-common and >=1 over control. This experiment tests only source generation.

The action chooser receives a `PublicView` and a frozen `Program`. It cannot access the `Game`, hidden-rack split, bag order, or RNG. The runner logs only seed, stage/policy ID, completion, eligibility, and descriptor; the result stores program metadata/archive statistics but no position, rack, history, action, or value.

## Seed audit

- Bootstrap 8711001-8711064; mutation/control 8711065-8711096; held-out 8711097-8711160.
- Line-aware exact-token and interval-overlap audit against `docs/plan/benchmark-seeds.md` and `EXPERIMENT_REGISTRY.md` passed with no collision (M871 reservation lines excluded).
- Local NWL23 only, no cloud/external upload, no official Macondo seeds.

## Runtime and exact commands

Python 3.13.14 via `mitsake/.venv/Scripts/python.exe`. From `mitsake/`, set `$env:SCRABBLE_ENGINE='python'`, `$env:SCRABBLE_NATIVE='0'`, then run:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m871_qd_source.py
.\.venv\Scripts\python.exe scripts/m871_greedy_seeded_qd_source.py
```

900-second cap starts at runner entry and covers lexicon loading/games. Outputs are exclusive-create, per-game flushed, one-shot; controlled empty-archive/incomplete statuses write a result and do not analyze an unavailable held-out gate. No resume/replay. Any invoked seed retires the full reservation.

The configured NWL23 KLV2 asset is absent; Greedy and treatment features use the same repository fallback leave values.

## SHA-256 frozen inputs

```text
60bd51a5140fc070e3be61b936b67c88910c51a72b90e13f5ccf2ffe753547ed  ai-vault-scrabble/AI_Vault/experiments/M-871_greedy_seeded_qd_source_preregistration.md
808ffe9e9043d07e5dee92b3ab5cf18f3a01ec42de1ad4e3ea87160f24bdcd75  mitsake/scrabble_engine/m871_qd_source.py
6b88b000b15ab31621440e1fb697ca844a9af2b12ff31ffc074db0da6ba7075f  mitsake/scripts/m871_greedy_seeded_qd_source.py
737cfe37b5dc68db2d96d32ca414453dea537daf706659a731f1e4eb91ff6c01  mitsake/tests/test_m871_qd_source.py
7d2a131cdf907ad4cd6a47172ac1914dbf463cd28b453da2efc163da971b3952  mitsake/scrabble_engine/m869_qd_source.py
12b105683e8b1c0ee126f12970935ceefef613acd8f19d2f7570d182af2ee3e1  mitsake/scrabble_engine/agents.py
75db005303611ff73c5ec6bcc47ff34ae7fcd1818c918de0316c36d4e9db408e  mitsake/scrabble_engine/game.py
418dbf7b346bc37321d3b7d883c233fb1f8f5961874b16e3bc5844b625630d5b  mitsake/scrabble_engine/board.py
8306a58d39e1cc090d46ddec0078e81c67e4e233ec37ac188a3574d8579f5a22  mitsake/scrabble_engine/moves.py
```

```text
a3b0c309748b8208831fea7bf064f542f47393d422c8981a7db3c497946ac8a2  mitsake/scrabble_engine/move_gen_context.py
d4284c0ae98ebebbe6a230c1cc7c10be33f346cd12859af99a052e146b336f68  mitsake/scrabble_engine/rules.py
84e67115f418dc058b718207ab5c11ba550745a053bf5b90450b6c75e0166c36  mitsake/scrabble_engine/tiles.py
aaa145b5650485ad823ea919c128fece1544033eb1c53b6dd27b9b5bc10f58c2  mitsake/scrabble_engine/evaluate.py
2c7366125387af1aee779e4f392153e4126d158a0a2b90a1cbce62020082d0e0  mitsake/scrabble_engine/lexicon.py
7140bd6f73b19825c3a5be4d80caab226eeabea2de3f09d42a51622275392555  mitsake/scrabble_engine/m675_information_set.py
45f4f99b3760642e6af9bcb4a60831105a1a0b8e96497c3036ca5ec6bf3dbaf3  mitsake/scrabble_engine/klv2_reader.py
4980840dcf6960a9fe47727e81b702860ec22258426cb28d8054a45e7f91b65d  mitsake/scrabble_engine/kwg_reader.py
fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b  mitsake/lexicons/nwl23.txt
41c6379f3d16585bc0181850ed36b9b39c160251e55464debffe360973da23c9  mitsake/pyproject.toml
```

## One-shot procedure

1. Recompute all 19 listed hashes and compare exactly before tests.
2. Run only the focused test module once. On failure, preserve output and retire the complete range; do not repair/replay under these labels.
3. If tests pass and hashes remain exact, run the frozen runner once.
4. Independently audit row schema/counts, seed schedule/pairing, archive program metadata, <=9 cell support, completion, raw hashes, and absence of state/action payloads.
5. Update results/disposition and route M872 to a different family. No champion/default change.
