# M871 source freeze v02

**Frozen:** 2026-11-22, after preregistered Amendment 06 and before focused tests/game execution. v01 remains immutable and retired. The only implementation change is the test fixture call arity; the algorithm and registered criteria are unchanged.

Fresh seed audit: `M-871_seed_audit_v02.json`; 8712001-8712160 has zero exact-token and interval collisions against the frozen audit sources. Fresh schedule is 64 bootstrap, 32 offspring/control identities (64 games), and 64 held-out paired identities (128 games), maximum 256 games, 900-second cap. Local NWL23, no external upload.

Run from `mitsake/` with `$env:SCRABBLE_ENGINE='python'` and `$env:SCRABBLE_NATIVE='0'`:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m871_qd_source.py
.\.venv\Scripts\python.exe scripts/m871_greedy_seeded_qd_source.py
```

Recompute all listed hashes before the focused suite. Run that suite once. The runner runs once only if every test passes; otherwise retire the full fresh range. Do not repair or replay after a failure. Output remains exclusive-create and per-game flushed. The deterministic replay fixture uses only local test seed 2; registered game seeds begin at 8712001.

## SHA-256 frozen inputs

```text
b6bc9f8fe8e3dbf1809669358e922f3f1e2e3a72d5337ef20b739610b575b1b3  ai-vault-scrabble/AI_Vault/experiments/M-871_greedy_seeded_qd_source_preregistration.md
808ffe9e9043d07e5dee92b3ab5cf18f3a01ec42de1ad4e3ea87160f24bdcd75  mitsake/scrabble_engine/m871_qd_source.py
6b88b000b15ab31621440e1fb697ca844a9af2b12ff31ffc074db0da6ba7075f  mitsake/scripts/m871_greedy_seeded_qd_source.py
2387e790457da3f3f29bb4aa9e4010421d0e7050068b1fdad3b0c37d0970aa7d  mitsake/tests/test_m871_qd_source.py
7d2a131cdf907ad4cd6a47172ac1914dbf463cd28b453da2efc163da971b3952  mitsake/scrabble_engine/m869_qd_source.py
12b105683e8b1c0ee126f12970935ceefef613acd8f19d2f7570d182af2ee3e1  mitsake/scrabble_engine/agents.py
75db005303611ff73c5ec6bcc47ff34ae7fcd1818c918de0316c36d4e9db408e  mitsake/scrabble_engine/game.py
418dbf7b346bc37321d3b7d883c233fb1f8f5961874b16e3bc5844b625630d5b  mitsake/scrabble_engine/board.py
8306a58d39e1cc090d46ddec0078e81c67e4e233ec37ac188a3574d8579f5a22  mitsake/scrabble_engine/moves.py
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
fd9de6b31a51a4522df21a35743cfef4e7affd874f07a43594415c2d35be0c5a  ai-vault-scrabble/AI_Vault/experiments/M-871_v02_correctness_amendment.md
4d8db8858330bbf8ff4285189ae30ee044287f6ac1dcc5ce7ab1894ff8d31b5d  ai-vault-scrabble/AI_Vault/experiments/M-871_seed_audit_v02.json
```
