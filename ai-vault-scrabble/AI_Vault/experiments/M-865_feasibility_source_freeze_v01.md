# M865 feasibility source freeze v01

**Freeze point:** 2026-11-22, before focused tests or any feasibility-frame seed invocation. This snapshot covers the preflight stage only; the QD source/pilot/oracle stage requires a separate v02 freeze before any source-frame seed is touched.

## Frozen SHA-256

| File | SHA-256 |
|---|---|
| `ai-vault-scrabble/AI_Vault/experiments/M-864_three-family_slate.md` | `9cd1f1c2e8c08816832df4ce259b491383cf4345628a171f50a1b76705f37896` |
| `ai-vault-scrabble/AI_Vault/experiments/M-865_qd_support_regret_preregistration.md` | `5db606091ee3dc9e3ab8bbc201d43f119757128a45bf33edf57b49762189a30e` |
| `mitsake/scrabble_engine/m865_qd.py` | `7b8963a881f01621f72a070a557137a52f177dc37def079186161ec2f9418257` |
| `mitsake/scripts/m865_feasibility.py` | `1d0580ff8eb361a8d73101c3c4ea4a3d5a1f8f11c14bf32b2784359c9038ecce` |
| `mitsake/tests/test_m865_qd.py` | `351851253f04f92cfbf857e539274b5759ff4f9554fa902e295e54483559288e` |
| `mitsake/scrabble_engine/agents.py` | `12b105683e8b1c0ee126f12970935ceefef613acd8f19d2f7570d182af2ee3e1` |
| `mitsake/scrabble_engine/game.py` | `75db005303611ff73c5ec6bcc47ff34ae7fcd1818c918de0316c36d4e9db408e` |
| `mitsake/scrabble_engine/moves.py` | `8306a58d39e1cc090d46ddec0078e81c67e4e233ec37ac188a3574d8579f5a22` |
| `mitsake/scrabble_engine/board.py` | `418dbf7b346bc37321d3b7d883c233fb1f8f5961874b16e3bc5844b625630d5b` |
| `mitsake/scrabble_engine/tiles.py` | `84e67115f418dc058b718207ab5c11ba550745a053bf5b90450b6c75e0166c36` |
| `mitsake/scrabble_engine/lexicon.py` | `2c7366125387af1aee779e4f392153e4126d158a0a2b90a1cbce62020082d0e0` |
| `mitsake/scrabble_engine/m675_information_set.py` | `7140bd6f73b19825c3a5be4d80caab226eeabea2de3f09d42a51622275392555` |
| `mitsake/lexicons/nwl23.txt` | `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b` |

## Runtime and commands

- Python 3.13.14: `mitsake/.venv/Scripts/python.exe`.
- Focused tests: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m865_qd.py -q` from repository root.
- One-shot feasibility frame (only after all focused tests pass): `mitsake/.venv/Scripts/python.exe mitsake/scripts/m865_feasibility.py` from repository root.
- Feasibility labels: local simulator seeds 8651001-8651264; 900-second cap; output journal stores event metadata/descriptors only, no root state or values. Full gates are frozen in the preregistration.
- If any checksum or test fails, do not invoke the feasibility runner. If the runner is invoked, do not resume or replay. No source frame, official seed, Macondo, or competitive match is part of v01.
