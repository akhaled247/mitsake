# M867 source-population source freeze v03

**Freeze point:** 2026-11-22, after amendments 01 and 02 and before focused tests or any M867 seed invocation. v01 and v02 stopped at pre-run audits; no tests or seeds were invoked.

## Frozen SHA-256

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-866_three-family_slate.md` | `6a9f8c72916e546d6473c58a28f9daafe79c8f972901f97e278febd7b1cef13b` |
| `ai-vault-scrabble/AI_Vault/experiments/M-867_policy-population_source_preregistration.md` | `c5ce371924acf46c7ebb9d522495acbd8da7040d4d064275ef4bb53b78a702ca` |
| `mitsake/scrabble_engine/m867_source_population.py` | `e23b0cf89d0f1f246391e7c891058b9468c702e76ea10dbe5d8f2d754dc52374` |
| `mitsake/scripts/m867_policy_population_source.py` | `59997a0063ed8a216316574261afd2deee373afdd223edc3464af53bf41fb7bc` |
| `mitsake/tests/test_m867_source_population.py` | `95e7f6dfc30c1b5835b1f43342352ed0e6465b8577362e8b128c7738765a9504` |
| `mitsake/scrabble_engine/m865_qd.py` | `7b8963a881f01621f72a070a557137a52f177dc37def079186161ec2f9418257` |
| `mitsake/scrabble_engine/agents.py` | `12b105683e8b1c0ee126f12970935ceefef613acd8f19d2f7570d182af2ee3e1` |
| `mitsake/scrabble_engine/evaluate.py` | `aaa145b5650485ad823ea919c128fece1544033eb1c53b6dd27b9b5bc10f58c2` |
| `mitsake/scrabble_engine/game.py` | `75db005303611ff73c5ec6bcc47ff34ae7fcd1818c918de0316c36d4e9db408e` |
| `mitsake/scrabble_engine/lexicon.py` | `2c7366125387af1aee779e4f392153e4126d158a0a2b90a1cbce62020082d0e0` |
| `mitsake/scrabble_engine/move_gen_context.py` | `a3b0c309748b8208831fea7bf064f542f47393d422c8981a7db3c497946ac8a2` |
| `mitsake/scrabble_engine/moves.py` | `8306a58d39e1cc090d46ddec0078e81c67e4e233ec37ac188a3574d8579f5a22` |
| `mitsake/scrabble_engine/board.py` | `418dbf7b346bc37321d3b7d883c233fb1f8f5961874b16e3bc5844b625630d5b` |
| `mitsake/scrabble_engine/rules.py` | `d4284c0ae98ebebbe6a230c1cc7c10be33f346cd12859af99a052e146b336f68` |
| `mitsake/scrabble_engine/tiles.py` | `84e67115f418dc058b718207ab5c11ba550745a053bf5b90450b6c75e0166c36` |
| `mitsake/scrabble_engine/m675_information_set.py` | `7140bd6f73b19825c3a5be4d80caab226eeabea2de3f09d42a51622275392555` |
| `mitsake/lexicons/nwl23.txt` | `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b` |

| `ai-vault-scrabble/AI_Vault/experiments/M-867_amendment01_seed_audit.md` | `0dd06ace2a6bc5c5ce56e8aa30bb956ff4b2d14269ac70caeabc59c6ca717218` |
| `ai-vault-scrabble/AI_Vault/experiments/M-867_amendment02_freeze-transcription.md` | `e95bc075cf257ef03e9ee98136640cda8b4610d9700a338acc30dd0edc5b9bc9` |
| `ai-vault-scrabble/AI_Vault/experiments/M-867_policy-population_source_freeze_v01.md` | `c3fc831c7d12d1d8e1db174f840aa20f18e73e5ea79f66ee9ab5b4fdb86fd237` |

## Pre-execution seed collision audit

A corrected exact-token and numeric-interval audit against `docs/plan/benchmark-seeds.md` and `AI_Vault/EXPERIMENT_REGISTRY.md` found no exact-ID collision or range overlap for 8661001-8661128. Amendment 01 records the two earlier invalid/unbounded audit attempts; neither executed an M867 test or seed.

## Runtime and commands

- Python 3.13.14: `mitsake/.venv/Scripts/python.exe`.
- Freeze execution environment to `SCRABBLE_ENGINE=python` and `SCRABBLE_NATIVE=0`; legal move generation and both source policies must run through the frozen Python modules.
- Focused tests: `$env:SCRABBLE_ENGINE=python; $env:SCRABBLE_NATIVE=0; & mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m867_source_population.py -q` from repository root.
- One-shot source comparison, only after focused tests pass: `$env:SCRABBLE_ENGINE=python; $env:SCRABBLE_NATIVE=0; & mitsake/.venv/Scripts/python.exe mitsake/scripts/m867_policy_population_source.py` from repository root.
- Frame: 8661001-8661128; 128 paired seeds, 256 game invocations, 900-second cap. Do not resume/replay after any invocation.
- Durable outputs under `ai-vault-scrabble/AI_Vault/experiments/children/M-867/` contain metadata/descriptors only; no board/rack/history/action/value.
- Hash or focused-test failure stops before all source seeds. Any runner invocation retires the full frame; no replacement. Full gates are frozen in the preregistration.
