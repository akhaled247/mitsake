# M863 source freeze v03

**Freeze time:** 2026-11-22, after amendments 01 and 02 and before any M863 test or runner execution. v01 and v02 stopped at pre-execution hash audits. No test or registered stream has started. This is the final permitted source freeze for M863.

## Frozen input SHA-256 (copied from the filesystem hash output)

| File | SHA-256 |
|---|---|
| `experiments/M-863_three-family_slate.md` | `b37c45d4091dc60b4a29484159fad7b60d7e015878ddaad4aa08f0314a67efae` |
| `experiments/M-863_frozen_policy_evaluation_preregistration.md` | `1c2917758f7ddbf174f076a63f9e38102dbd260e44eb6085e9bc96a7c201808c` |
| `mitsake/scrabble_engine/m863_frozen_eval.py` | `c73dd5f38c41cb33a43f6460fdf9a5846ed32457f0e3f17a2b5b0386d8ccf1d0` |
| `mitsake/scripts/m863_frozen_eval.py` | `b9677d3c5849e58b881b6349f2307719531226d7ecbf91ea811da4871f3a680c` |
| `mitsake/tests/test_m863_frozen_eval.py` | `615d00211f64b587da4f184311a73aa75f597300e1c70b2580d9b45f3c5fbf6e` |

## Runtime and frozen execution

- Python: `mitsake/.venv/Scripts/python.exe`, Python 3.13.14.
- Run focused suite once: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m863_frozen_eval.py -q` from repository root.
- Only if all tests pass, run confirmation once: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m863_frozen_eval.py` from repository root.
- Combined cap: 30 seconds. Stop on a hash or test failure; do not retry. Runner writes the registered results JSON/Markdown once.
- Confirmation stream labels are 8630129-8630640; 8630001-8630128 remain unused. The paired-work schedule, 2x3 exact table, primary estimator-error gate, diagnostic decision-regret metric, and bootstrap seed 86308600 are frozen in the preregistration.

No production default, champion, threshold, benchmark, or Scrabble asset is modified. A successful synthetic mechanism result cannot be described as a Scrabble strength gain.
