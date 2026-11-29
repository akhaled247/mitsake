# M869 source freeze v04

**Frozen:** 2026-11-22, before focused tests or game execution. This supersedes v01-v03 before tests/seeds; none was executed. A command audit found that v03 used the wrong `.\.venv` path for the documented `mitsake/` working directory. V04 corrects it to `.\.venv`; no code, hypotheses, seeds, criteria, or budgets changed. Run only v04. Any input hash mismatch stops this freeze.

## Registered hypothesis and execution boundary

Read `M-869_qd_policy_source_preregistration.md` with Amendments 01-05. Primary family: Root candidate generation/action support. The QD search evolves phase-conditioned public-view-only move ranking programs, archives one per attainable descriptor with genes/hits/lineage in the result, and compares a frozen archive against paired-initial-deal Greedy controls on held-out NWL23 games. The maximum descriptor support is nine. The only advancement gate is >=3 treatment parity-common cells and >=1 over control. This source experiment cannot support strength claims.

The chooser API accepts `PublicView` plus genome. Eligibility uses public unseen multiset, acting rack, opponent rack size, board, bag count, and legal-play count. The simulator may hold full game state to advance rules but never passes private racks, bag order, or RNG to the policy or descriptor function. The runner stores only seed/stage/policy ID/completion/eligibility/descriptor rows plus result-level policy genomes/archive metadata; it omits all game positions, hands, history, actions, and values.

## Seeds / collision audit

- Discovery 8691001-8691064; held-out 8691065-8691096.
- A line-aware exact-token and interval-overlap audit against `docs/plan/benchmark-seeds.md` and `EXPERIMENT_REGISTRY.md` found no collision, excluding M869 reservation entries.
- Local diagnostic only. No cloud/external upload and no official Macondo seed modification.

## Runtime and one-shot commands

Python 3.13.14 (`mitsake/.venv/Scripts/python.exe`). From `mitsake/`, set `$env:SCRABBLE_ENGINE='python'`, `$env:SCRABBLE_NATIVE='0'`, then run:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m869_qd_source.py
.\.venv\Scripts\python.exe scripts/m869_qd_policy_source.py
```

600s overall cap begins before lexicon load. Event journal is exclusively created and each arm's row is flushed immediately. Controlled incomplete, initial empty archive, and final archive-diversity stops write explicit terminal result statuses and do not adjudicate held-out coverage. Unexpected exceptions retain whatever event rows were flushed and prohibit resume/replay. Stop on the first hash mismatch or focused test failure.

Configured `NWL23.klv2` is absent, so both treatment and Greedy use the existing local placeholder leave values. This is identical in both arms and does not alter the registered descriptor endpoint.

## Frozen input SHA-256

```text
5dacc748589b26a4ca655ec7cba972e93598bf14362901ccae928fa21e02d582  ai-vault-scrabble/AI_Vault/experiments/M-869_qd_policy_source_preregistration.md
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

## Procedure

1. Recompute all input hashes and compare them to this artifact.
2. Run only the focused tests once; stop on failure without repair or replay under these labels.
3. If all pass, run the one-shot source runner exactly once under 600s.
4. Independently audit event schema/counts, paired initial seeds, policy schedule/archive, descriptors <=9, terminal status, output hashes, and absence of position/action data.
5. Record results/disposition and next family route. No production/champion update follows M869.

