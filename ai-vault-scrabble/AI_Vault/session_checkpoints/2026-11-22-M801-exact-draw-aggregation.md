# Checkpoint: M801 exact final-draw aggregation

## Current state

Champion/defaults unchanged. Latest competitive baseline remains M794, which did not pass its strength gate. M795/M796 were invalidated operationally by Modern Standby; no competitive run was started in this cycle. The current Windows host remains unsuitable for long Macondo panels; next official seed 20297485 remains unreserved.

## Closed work

- M797/M798 had state-generator feasibility failures (0/8 and 4/8, zero searches).
- M799 sustained legal interventions reached 8/8 one-bag states, but the first native search call ran under global Python and failed diagnostic retrieval. That state is excluded from M800; no M799 result is inferred.
- M800 used seven untouched M799 states under the project venv. All 14 calls returned and actions matched; every arm hit the 6s cap, zero full paired world sets, and treatment cross-world hits occurred in 3/7.
- M801 tested exact multiplicity aggregation on fresh seeds 8010001-8010008. Rust parity passed for duplicate-face+blank and all-distinct pools across two legal candidates. Fresh cohort: 8/8 positions, 16/16 calls, same finalist support, seven positions with duplicates. No action mismatch, but all arms hit cap; treatment completed no additional physical-equivalent mass; median mass ratio 1.00 and mass-per-node ratio 0.962. Mechanism gate failed; no strength evidence.

## Source changes and reproduction

Opt-in configuration `depth2_peg1_group_duplicate_draws` is wired through SearchAgent, native bridge, and Rust PEG evaluation. It remains false by default. The evaluator groups equal `Tile` values and weights returned values/completed-world accounting by multiplicity. Focused Rust parity test passed; `maturin develop --release`, M801 preflight, and the bounded paired pilot passed execution checks. M801 source freeze/position/result artifacts are immutable.

## Next experiment

M801 revealed an all-or-nothing scheduling issue: `bounded_peg_iterative_tt` discards earlier completed depths on a later timeout, and the outer evaluator visits one hidden world at a time. Preregister an opt-in round-robin design that advances every finalist × unique-world pair at a common depth before deepening, preserves only a horizon completed for every required pair, and compares root candidates at identical horizons. First implement a deterministic exact parity fixture and forced interruption test; then collect fresh legal positions and run a short equal-budget diagnostic. If a full common shallow horizon cannot fit, reject the scheduling design without weakening integrity gates. Keep the M801 grouped-world flag as an unpromoted research candidate and do not reuse seeds 7970001-8010008.
