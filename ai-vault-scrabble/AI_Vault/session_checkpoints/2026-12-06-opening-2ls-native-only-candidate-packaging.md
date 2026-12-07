---
title: Opening-2LS native-only candidate packaging
audience: agent
agent_load: default
---

# 2026-12-06 opening-2LS native-only candidate zip

Packaging only. No source/test/TASK/RESEARCH_LOG/seed-registry edits. Existing bundles untouched.

## Artifacts

- `experiments/BENCH-opening-2ls-native-only-candidate.zip` sha256 `4bf3cadbf9b93c4b896ab62213debba4b49f2df98e612f6cd0bc196f510114af` (1803076 bytes)
- sidecar `BENCH-opening-2ls-native-only-candidate.manifest.json`

Members copied from `BENCH-fused-word-score-candidate.zip` (`88bf1b05…c27424ce`). Only `scrabble_native/scrabble_native.cp313-win_amd64.pyd` replaced.

## Native hashes

- baseline pyd `90940981d61945dcff623df9f0176033ee8837e1ea807a43294c5022f3eb6abf`
- candidate/venv/opening-2ls snapshot pyd `9f94c55650a63bc817541910908f44afd36ff60ed89f729b31ea6522c15d9f59` (2932736 bytes; matches installed release `.pyd` and `BENCH-opening-2ls-candidate.zip`)
- PDB and all Python members identical to fused-word-score zip

## Preflight

`paired_engine_benchmark.py --validate-only` reached `require_native_only_bundle_delta` (hybrid accepted). Then `_require_fresh_block` failed: `seed block 20298715-20298754 overlaps a seed id or range stated elsewhere in the seed ledger`. No workers, no registry mutation, no matches. Dirty tree left in place.
