# M-197 — Endgame eligibility in search (call-path)

**Spec:** M-178 / M-179

## Implementation

No `search.rs` change required: `SearchAgent.choose` runs `public_view_exact_eligible` → `native_solve_exact` / `solve_exact` **before** `native_search_choose_depth2`. `ex182_search_agent()` keeps default `exact_endgame=True` (EX-182 champion kwargs unchanged).

## Tests

`tests/test_m179_endgame_alignment.py::test_ex182_court_exact_path_before_rust_depth2`

```text
python -m pytest tests/test_m179_endgame_alignment.py -q
```
