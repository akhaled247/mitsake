# M767 disposition: persistent workers for paired halving

**Status:** diagnostic complete; practical gate failed; no competitive-strength claim.

## Integrity and result

All 24 preregistered NWL23 ply-20 positions passed the frozen integrity checks. Both implementations used the same ordered 12 roots and exact 96-evaluation paired-halving schedule; there were no fallbacks or cap hits. The selected move and ordered roots matched across all four calls at every position.

Reusing one persistent worker set across elimination rounds reduced geometric decision wall by 3.3% (treatment/control 0.967) and process CPU by 4.6% (0.954). Persistent workers were faster in 16/24 positions by wall and 12/24 by process CPU. The preregistered practical gate required both ratios at or below 0.95 and at least 15/24 positions faster on both measures; it failed. Wall improvement was similar in both order groups (0.966 control-first; 0.964 treatment-first). CPU ratios were strongly order-sensitive (1.087 control-first; 0.844 treatment-first), so the CPU estimate is particularly unstable.

The source-level worker-reuse hypothesis has a small descriptive signal, but the implementation did not deliver the registered practical, consistent efficiency gain. Keep the implementation behind `MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS=1` for future diagnostics only; do not change defaults, rerun unchanged on these states, or present this as a strength/time package. No strength or Macondo seeds were used.

## Freeze correction

M767 source hashes match the frozen files. The freeze script initially pointed its native-extension field at the package `__init__.py`; the correction in `M-767_source_freeze.json` records the actual compiled binary path and digest (`scrabble_native.cp313-win_amd64.pyd`, SHA256 `26060fff4c346c9be074a15502f34ac84eacbc7a931c8ab2b0da4059fbcf705a`). This is the binary built before the M767 measurement and used by the frozen runner. The original package-file field remains for audit.

## Reproduction

From `mitsake/`, build the frozen source and run:

```powershell
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe scripts/m767_persistent_worker_bench.py --out ..\ai-vault-scrabble\AI_Vault\experiments\M-767_measurements.json
```

Preregistration, source freeze, complete raw per-position calls, and results are under `ai-vault-scrabble/AI_Vault/experiments/`. Diagnostic seeds 970000-970023 are retired. Next official Macondo seed remains 20297208.

## Next action

The best-supported remaining objective is to determine whether the previously tested 16-worker Mitsake package has a reproducible spread advantage over pinned Macondo SIMMING while retaining its large observed per-game thinking-time margin. M768 will freeze that exact package and use fresh seat-swapped confirmation clusters; it will not include the paired or persistent allocator treatments. See the separate preregistration and frozen seed block.
