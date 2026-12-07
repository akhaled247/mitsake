# 2026-12-06 exact-endgame snapshot clone audit

## Candidate considered

`endgame.rs::clone_for_search` copies each exact-search child snapshot and calls:

```rust
rng_state: Python::attach(|py| snap.rng_state.clone_ref(py)),
```

The proposed optimization was to share the RNG-state reference without attaching to Python for each node.

## Source check

- `lib.rs::solve_exact_endgame` and `solve_exact_endgame_bounded` call the Rust solver directly from their PyO3 function bodies. Neither uses `py.detach`; the Python GIL remains held throughout these searches.
- PyO3 0.29.3 source (`src/internal/state.rs::AttachGuard::try_attach`) returns an `Assumed` guard when the current thread is already attached. It does not call `PyGILState_Ensure` on this path.
- `Py::clone_ref` increments the Python object's refcount. Therefore the observed per-child work is an attached-state TLS check plus `Py_INCREF`, not a GIL reacquisition.
- Exact play/pass application does not use `rng_state`; bag refill is `Vec::pop`. Exchanges are not available to bag-empty exact search.
- Replacing this with `Arc<Py<PyAny>>` would still clone an atomic reference count and would not remove the per-child rack/board copies.

## Disposition

This candidate does not clear the bar as a substantial performance change. Do not implement it based on the “GIL attach” label alone. If reconsidered, first measure the attach/refcount share against rack/bag/board copies and move generation on the existing 16 full exact-solver fixtures. Require a paired full-solve timing improvement; M-668's 2.08x compact-key microbenchmark produced only a 1.0012 full-solve ratio.

Read-only Cursor audit only. No code, test, profile, benchmark, match, official seed, or promotion.
