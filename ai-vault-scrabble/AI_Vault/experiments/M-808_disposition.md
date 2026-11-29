# M808 disposition: bagless horizon agent integration passes focused gates

**Outcome:** local integration/correctness gate passed. **Strength status:** unknown; no match or official seed was used. **Promotion:** none; the route remains opt-in and production defaults/champion are unchanged.

## Results

- `maturin develop --release` completed successfully and rebuilt/installed the native extension.
- Focused Python suite: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m808_bagless_horizon_agent.py -q` — 6 passed. Coverage includes the default-off/config guard, dispatch boundaries, exact-endgame priority, parallel M794 compatibility, and a native bridge legality smoke test on a synthetic state.
- Focused Rust test `shared_root_alpha_beta_matches_independent_candidate_searches` passed, including deterministic interruption after a completed depth-one iteration.
- The integration routes only bag-empty combined rack totals 7-14 through the new evaluator; the existing exact route keeps priority at totals <=6. Nonempty-bag and out-of-band states do not activate it. The registered six-second evaluator cap and outer decision timing instrumentation are in place.
- No production default, champion, official seed, or Macondo panel changed or was used.

The M808 preregistration requested script preflight, but M808 is an agent integration with no independent match runner. The focused test invokes the actual native bridge as its smoke/preflight check; M806/M807 had already validated the native search API against the local interpreter environment. No competitive run was authorized in this experiment, and the known Windows Modern Standby host issue remains unresolved.

## Interpretation and limitation

This establishes opt-in integration correctness and basic native feasibility only. It does not establish strategic value. The M807 route disagreed with the default on 6/8 positions without an independent oracle, and its known limitation remains: the broad search omits pass when legal plays exist. No strength inference follows from the local checks or the direction of those disagreements.

## Reproduction

From repository root:

```powershell
maturin develop --release
mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m808_bagless_horizon_agent.py -q
cargo test --manifest-path mitsake/scrabble_native/Cargo.toml shared_root_alpha_beta_matches_independent_candidate_searches
```

M807 local feasibility artifacts are in `M-807_bagless_horizon_endgame_{freeze,positions,progress,results}.json*`; M808 integration is in `mitsake/tests/test_m808_bagless_horizon_agent.py` and the corresponding `SearchAgent`/native bridge changes. M807 source hashes matched at its freeze time; current source naturally differs because M808 adds the production-path integration.

## Continuation

Keep the route opt-in. The next research action is a fresh, preregistered competitive development screen against the pinned M794 depth-two package, under equal worker and total thinking-time budgets, using the fresh official seed 20297485 only after a suitable always-awake host is established. Include the pass-action limitation in the treatment definition or resolve it in a separately preregistered correctness/mechanism experiment. Do not reuse retired local cohorts or seeds. M794 remains the latest valid competitive screen and did not pass its advancement gates.
