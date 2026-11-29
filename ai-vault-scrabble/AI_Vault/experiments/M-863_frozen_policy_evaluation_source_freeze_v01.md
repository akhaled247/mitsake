# M863 source freeze v01

**Freeze time:** 2026-11-22, before any M863 test or runner execution. No M863 confirmation stream, fixture, or test has yet been run.

## Frozen inputs and SHA-256

| File | SHA-256 |
|---|---|
| `experiments/M-863_three-family_slate.md` | `b37c45d4091dc60b4a29484159fad7b60d7e015878ddaAD4AA08F0314A67EFAE` |
| `experiments/M-863_frozen_policy_evaluation_preregistration.md` | `1c2917758f7ddbF174f076A63F9E38102DBD260E44EB6085E9BC96A7C201808C` |
| `mitsake/scrabble_engine/m863_frozen_eval.py` | `c73dd5f38c41cb33a43f6460df9a5846ed32457f0e3f17a2b5b0386d8ccf1d0` |
| `mitsake/scripts/m863_frozen_eval.py` | `b9677d3c5849e58b881b6349f2307719531226d7ecbf91ea811da4871f3a680c` |
| `mitsake/tests/test_m863_frozen_eval.py` | `615d00211f64b587da4f184311a73aa75f597300e1c70b2580d9b45f3c5fbf6e` |

## Runtime and exact commands

- Python: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- Focused correctness: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m863_frozen_eval.py -q` from repository root.
- Confirmation runner (only after all focused tests pass): `mitsake/.venv/Scripts/python.exe mitsake/scripts/m863_frozen_eval.py` from repository root.
- Combined parent cap: 30 seconds. Stop if the focused suite fails; do not start the runner. The runner writes the registered results JSON/Markdown once, over the previously nonexistent M863 output paths. Do not rerun or alter frozen code/criteria after seeing outputs.

## Frozen design

Confirmation seeds 8630129-8630640 only; 512 paired streams; 240 normal draws per algorithm per stream. Discovery labels 8630001-8630128 remain unused. Same-sample max uses 40 outcomes per continuation; freeze-then-evaluate uses 20 selection outcomes per continuation and 60 fresh outcomes for the selected policy. The exact 2x3 table, metrics, bootstrap seed, and pass gates are in the preregistration. No source-derived theorem or Scrabble transfer claim is made.

If a test, hash check, or runner integrity check fails, retain this version and the output, classify the stop, and do not retry under M863. No repository default or champion is changed.
