# Checkpoint: M808 bagless horizon integration closed

## State

- Champion/defaults unchanged; `bagless_horizon_endgame` is opt-in only.
- M794 remains the latest valid competitive screen: paired +6.0, 95% CI [-26.32,+38.32], no advancement. M795/M796 have no strategic inference due Modern Standby.
- M807's known-rack, common-horizon greedy-leaf search reached depth six on 8/8 fresh bag-empty states, with 146-4,645 ms total decision wall. This is feasibility, not strength; it disagreed with default on 6/8 and lacked an independent value oracle.
- M805 all-or-nothing exact search completed only 1/8 under six seconds; do not rerun or retune that package.
- M808 integration gates passed: release extension build, six focused Python tests, focused Rust same-horizon/interruption parity. No competitive evaluation and no official seed consumed.
- M808 implementation has a known omission: no pass root is searched when legal plays exist. Preserve this limitation in any subsequent evaluation or address it under a distinct preregistered experiment.
- Windows host remains unsuitable for long Macondo panels. Fresh official seed 20297485 remains unreserved.

## Artifacts

- `experiments/M-804_disposition.md` through `experiments/M-808_disposition.md`
- `experiments/M-807_bagless_horizon_endgame_{freeze,positions,progress,results}.json*`
- `experiments/M-808_bagless_horizon_agent_integration_preregistration.md`
- `mitsake/tests/test_m808_bagless_horizon_agent.py`

## Next action

Resolve the competitive execution host before launching a panel. Then preregister a fresh M808 treatment screen against pinned M794, compare total Mitsake decision wall/CPU under the owner's equal-budget conditions, and use only fresh official seed 20297485. Freeze the candidate and runner first; do not inspect interim outcomes or promote on a local mechanism result.

Reproduction of local checks from the repository root:

```powershell
maturin develop --release
mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_m808_bagless_horizon_agent.py -q
cargo test --manifest-path mitsake/scrabble_native/Cargo.toml shared_root_alpha_beta_matches_independent_candidate_searches
```
