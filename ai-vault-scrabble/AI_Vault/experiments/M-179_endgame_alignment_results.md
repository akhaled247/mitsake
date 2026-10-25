# M-179 — Endgame alignment slice results

**Spec:** M-178  
**Tests:** `tests/test_m179_endgame_alignment.py`, existing `test_rust_endgame_parity.py`

| Check | Status |
| --- | --- |
| CGP EG eligibility vs `public_view_exact_eligible` | **PASS** (`test_exact_eligible_implies_cgp_not_one_ply_eg`) |
| `solve_exact` / `native_solve_exact` hook oracle | **PASS** |

```text
python -m pytest tests/test_m179_endgame_alignment.py tests/test_rust_endgame_parity.py -q
```
