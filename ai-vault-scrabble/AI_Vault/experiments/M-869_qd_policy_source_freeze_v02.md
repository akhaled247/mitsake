# M869 source freeze v02

**Frozen:** 2026-11-22, before focused tests or registered game execution. This version supersedes v01 before any test or label was invoked. V01's implementation was changed to satisfy the phase-switch, durable stop, and archived-genome requirements in preregistration Amendments 02, 04, and 05. V01 remains historical; run only v02. Any hash mismatch stops this freeze.

## Registered claim and current status

See `M-869_qd_policy_source_preregistration.md` including Amendments 01-05. Primary family: Root candidate generation/action support. A MAP-Elites archive evolves phase-conditioned move-ranking programs; every policy chooser receives only the acting `PublicView`. The archive and result preserve descriptor, 9-gene program, seed hits, and source policy IDs. Event rows omit boards, racks, histories, actions, values, and complete trajectories.

This is a source-coverage diagnostic, not a move-quality or strength test. The descriptor support maximum is nine. The held-out advancement gate is >=3 parity-common treatment cells and >=1 above paired Greedy.

## Seeds and source audit

- Discovery: 8691001-8691064; held-out: 8691065-8691096.
- A line-aware exact-token and interval-overlap audit against `docs/plan/benchmark-seeds.md` and `EXPERIMENT_REGISTRY.md` found no collision. The audit was performed after registration, excluding M869's own reservation lines.
- Local NWL23 only. No upload or external service. No production default/official Macondo seed change.

## Commands and environment

Python 3.13.14 at `mitsake/.venv/Scripts/python.exe`.
From `mitsake/`, set `$env:SCRABBLE_ENGINE='python'` and `$env:SCRABBLE_NATIVE='0'`, then run:

```powershell
..\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m869_qd_source.py
..\.venv\Scripts\python.exe scripts/m869_qd_policy_source.py
```

The runner has a 600s total cap, exclusively creates its output, flushes each individual game row, and writes an explicit compact status for registered empty-archive/diversity/incomplete stops. It never resumes an existing output. Any invoked seed label is retired if stopped; only complete held-out data can adjudicate the coverage gate. Expected raw outputs: `experiments/children/M-869/source_events.jsonl` and `source_result.json`.

## SHA-256 inputs

```text
f8100dd08b8015a26b8d9db330fca64ad05d79fdad91506181a3a7952a1e5a8a  ai-vault-scrabble/AI_Vault/experiments/M-869_qd_policy_source_preregistration.md
7d2a131cdf907ad4cd6a47172ac1914dbf463cd28b453da2efc163da971b3952  mitsake/scrabble_engine/m869_qd_source.py
de2657773680c56fa02972411a2501a81987e4598945e2c424a686422db656bc  mitsake/scripts/m869_qd_policy_source.py
d04371c9b9f8a41dd9c6222d0a701f57336a3f520893b2cf88cf94a5f10fb7a3  mitsake/tests/test_m869_qd_source.py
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

The configured NWL23 KLV2 asset is absent; both the treatment and Greedy control use the same repository leave-value fallback. This affects strategic interpretation, not the registered public-state source-coverage endpoint.

## One-shot procedure

1. Recompute and compare every hash above. Stop on mismatch.
2. Run the focused test command once. Any failure stops this freeze; do not repair/replay on these labels.
3. If tests pass, run the runner once with the frozen environment/cap.
4. Verify raw row schema/counts, initial seed pairing, policy assignment, descriptor support, status, and hashes independently.
5. Record the result/disposition and route the next hypothesis. No strength claim or champion change follows any M869 outcome.
