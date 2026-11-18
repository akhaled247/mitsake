# M642 prelabel manifest metadata correction

**Date:** 2026-11-15. **Status:** documented before any M642 posterior calls or rack-label scoring.

## Finding

The frozen M642 collector completed all 80 reserved games. The collector wrote a complete manifest with exact panel, turn-stream, and log hashes, but its frozen manifest-construction code omitted the `freeze_sha256` field. The frozen predictor stopped at its manifest guard before JSON replay, cohort selection, posterior calls, or label scoring. The original collector manifest, turn stream, panel, log, and implementation freeze remain unchanged.

The collector's prelaunch path verified all 43 frozen inputs before spawning its worker. Its completion manifest verifies the byte counts and SHA-256 values of the panel, turn stream, and log. The correction runner independently checks those raw artifact hashes, all 80 panel seeds/game indices, every turn's M642 identity and seed mapping, then calls the unchanged frozen public replay, selector, and prediction functions. It derives the omitted freeze digest from the existing implementation-freeze file and writes a separate corrected-manifest sidecar. It does not read rack labels for selection or prediction.

The frozen scorer remains unchanged. A thin prelabel wrapper supplies the corrected-manifest sidecar to that scorer, which rechecks the implementation freeze, frozen prediction hash, panel/turn hashes, public replay, and rack-label replay before scoring. Correction-script and original/corrected manifest hashes are written into prediction and score artifacts.

## Scope and decision

This corrects missing provenance metadata only. The reserved seeds, collected games, public selector, 64-particle proposals, common RNG seeds, likelihoods, 500 ms budgets, Brier metric, bootstrap procedure, thresholds, and opponent configuration are unchanged. No labels or M642 outcomes were viewed before documenting this correction. The original missing field remains preserved in the original manifest; the derived field is stored only in the sidecar.

If any byte-level artifact, panel seed, turn identity, or source-freeze check fails, stop and preserve the cohort without scoring. Do not replace or reuse seeds.

## Reproduction

After verifying no prediction artifact exists, run from `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m642_prelabel_manifest_correction.py
```

After the label-blind prediction artifact and its hash freeze have been written and checked, run:

```powershell
.\.venv\Scripts\python.exe scripts\m642_score_prelabel_correction.py
```

The correction runner hashes itself and the scoring wrapper in the archived artifacts. No champion/default/strength inference follows from this rack-prediction experiment.
