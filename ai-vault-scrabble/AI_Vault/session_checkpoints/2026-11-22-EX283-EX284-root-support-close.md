# EX-283 / EX-284 root-support checkpoint

## Authority and state

The current 2026-11-22 owner directive restores the established-method integration/efficiency mission and stops M869/M873 discovery. Research-family rotation in `docs/spec/RESEARCH-DIVERSITY-POLICY.md` is suspended by the newer owner directive; correctness, seed, resource, provenance, and promotion safeguards remain active. No champion/default changed. No commits/pushes.

## Closed screens

- EX-283: seedless preflight passed; 24 local states captured; actual root-work ratio for 12x16 vs 24x9 was 1.09917 and failed the frozen [0.95,1.05] gate. No Mitsake decisions or Macondo calls were made. Labels 2830101-2830112 are retired. See `experiments/EX-283_disposition.md` and `EX-283_data/`.
- EX-284: fresh 24-state cohort, 12 early/12 late and 12 clusters. Root-work ratio 0.99027; process CPU 226.66/220.58 seconds, ratio 1.02756; both gates passed. Agreements were 11/24 treatment (24 candidates x 8 trials) and 12/24 control (12 x 16), difference -1/24; paired cluster-bootstrap 95% interval [-16.67,+8.33] percentage points. Reference move support was 22/24 vs 20/24. Each arm hit the depth-2 cap on 19/24 decisions, with substantial depth-1 fallback. No advancement or strength claim. Labels 2840101-2840112 are retired. See `experiments/EX-284_disposition.md` and `EX-284_data/`.
- EX-283/EX-284 output positions are not reusable for further tuning/evaluation.

## Reproduction

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/ex283_equal_work_root_support.py --preflight
& '.venv/Scripts/python.exe' scripts/ex283_equal_work_root_support.py --execute
& '.venv/Scripts/python.exe' scripts/ex284_equal_work_root_support.py --preflight
& '.venv/Scripts/python.exe' scripts/ex284_equal_work_root_support.py --execute
```

Both execute commands are one-shot and refuse to overwrite outputs. Raw telemetry, hashes, source freezes, rows and manifests are in their respective `EX-283_data/` and `EX-284_data/` directories.

## Next exact action

Re-rank the remaining pinned Macondo/Quackle/MAGPIE integration gaps using EX-284. The width-24 uniform package improved reference-action support but not selected-action agreement. Inspect the native paired-halving candidate-count constraints and prototype (only if compatible with current owner scope) a wider-root adaptive allocation schedule with exact root-work/fallback accounting on deterministic local fixtures. Do not reserve new seeds until feasibility/correctness is established. Any fresh screen needs a new EX ID and independent local labels. Full competitive panels remain blocked pending M796 host-suspend mitigation and M815 NWL23 processing-rights resolution; do not cloud-transfer NWL23 or invoke official match seeds meanwhile.