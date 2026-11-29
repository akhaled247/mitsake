# M869 source freeze v01

**Frozen:** 2026-11-22, before focused tests or registered game execution. **Status:** executable candidate; test runner next. Any source/hash mismatch stops this freeze. No seeds or game data have been run.

## Hypothesis and protocol

See `M-869_qd_policy_source_preregistration.md` including Amendments 01-03. Primary family: Root candidate generation/action support. The policy chooser accepts `PublicView` and a phase-conditioned 9-gene program; the collector holds the full game state but passes only public views to either policy. M865's impossible >=16-cell gate has been corrected; M869's descriptor universe has at most nine cells. The frozen held-out gate is >=3 treatment parity-common cells and at least one above paired Greedy control.

## Seeds and contamination audit

- Discovery: 8691001-8691064 (64 paired treatment/control initial tile shuffles).
- Held-out: 8691065-8691096 (32 paired initial tile shuffles).
- A line-aware exact-token and interval-overlap scan of `docs/plan/benchmark-seeds.md` and `EXPERIMENT_REGISTRY.md`, excluding this M869 reservation, found no collision with 8691001-8691096.
- Local NWL23-only diagnostic; no upload. No production defaults or official Macondo seed ledger changes.

## Runtime and commands

- Python 3.13.14 from `mitsake/.venv/Scripts/python.exe`.
- Environment: `SCRABBLE_ENGINE=python`, `SCRABBLE_NATIVE=0`.
- From `mitsake/`: focused command `..\\mitsake\\.venv\\Scripts\\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m869_qd_source.py` (PowerShell actual command recorded in session log after execution).
- One-shot command: `..\\mitsake\\.venv\\Scripts\\python.exe scripts/m869_qd_policy_source.py`.
- 600-second end-to-end wall cap. The runner opens the event file with exclusive creation, flushes each game row, stops on first incomplete game, and never resumes an existing output. Any invoked labels are retired on a stop.
- Expected artifacts: `experiments/children/M-869/source_events.jsonl` and `source_result.json`; raw rows contain only seed, stage/policy id, completion, eligibility, descriptor.

## SHA-256 inputs

```text
fa23d0f20342839310cd76d651a910942ac345a7ddf3ed203d1d65e8cd7b8b6b  ai-vault-scrabble/AI_Vault/experiments/M-869_qd_policy_source_preregistration.md
b918b7fc52e77a26e0127e5086988c327a6e775b1a8583ee1ca2d91e960183e1  mitsake/scrabble_engine/m869_qd_source.py
46d97fe23f58fc5a5ce50ab96c3e267cdc64580abf832d8f70b7354e983d7459  mitsake/scripts/m869_qd_policy_source.py
0627470164a34020341d64475d95cd273ee383d83d696dbe9adefb151ee8a128  mitsake/tests/test_m869_qd_source.py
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
```

NWL23 KLV2 asset is absent at the configured path, so `leave_value` uses the repository's documented placeholder leave values. This condition is frozen and limits interpretation of the discovered policies; both treatment features and Greedy control use the same local evaluator dependency.

## Pre-run audit checklist

1. Recompute the hashes above and compare byte-for-byte.
2. Run the focused tests once; any failure retires this freeze and all registered labels, without repair/replay under the same IDs.
3. If tests pass, run the one-shot runner once with the exact environment/command above and the 600s limit.
4. Independently audit event counts, schemas, seed-arm balance, policy counts, descriptor support, and raw hashes. Do not inspect or persist any hidden state (none is recorded).
5. Append results/disposition and update routing. A source-coverage pass is not strength evidence and does not promote or change defaults.
