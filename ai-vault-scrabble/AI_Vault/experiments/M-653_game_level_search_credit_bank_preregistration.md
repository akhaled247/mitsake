# M653 preregistration: game-level bounded search-credit bank

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (family streak becomes 1). **Secondary:** Runtime measurement. **Class:** local controller feasibility and replay diagnostic only; no Macondo panel, strength endpoint, seed reservation, default change, or promotion claim.

## Hypothesis

For a fixed per-own-turn search allowance `B`, a signed game-level credit ledger can safely transfer unused search wall from earlier decisions to later decisions while keeping cumulative charged search wall within cumulative credits, subject only to measured atomic-operation overrun. The mechanism is useful only if existing legal-turn traces show nontrivial unused budget and later turns can consume the bank without prolonged zero-budget starvation.

The ledger state before own decision `n` is `bank_n`. Credit `B` at the start of that decision, yielding `available_n = bank_n + B`; set the requested per-decision cap to `min(H, max(0, available_n))`, where `H` is a fixed hard per-turn cap. On completion, charge the preregistered elapsed interval `actual_n` and set `bank_(n+1) = available_n - actual_n`, with no positive-bank clamp. Negative balance is debt and reduces later caps. There is no debt forgiveness, decision skipping, or use of opponent time. Initial bank is zero. The ledger does not change `B`, `H`, the scoring objective, candidates, trial allocation, or search method.

## Smallest experiment and scope

Implement a pure, opt-in Python ledger and deterministic unit fixtures for: exact conservation (`sum(actual) + final_bank = N*B`), positive carry, hard-cap clamp, negative debt, zero cap under debt, fractional milliseconds, invalid inputs, and no cross-player/game leakage. Then replay the frozen M649 per-turn resource records as an explicitly exploratory resource trace, identifying Mitsake turns from the recorded search seat. Charge full `decision_elapsed_ms`; report requested caps, charged elapsed, balance, cap-hit/underuse counts, starvation decisions, and max positive overrun. This replay can establish accounting feasibility only. Its state sequence was generated under a different fixed-cap policy, so it cannot estimate treatment search work or strength.

No changes to SearchAgent, native search, benchmark harness, or EX-182 settings in M653. Do not run a game or reserve/use Macondo seeds. Preserve all existing user modifications and keep the helper/controller disconnected from production defaults.

## Gates and falsification

Tier-1 pass requires all ledger invariants to hold exactly (within floating representation tolerance), deterministic replay, no leakage between games/players, and a reproducible trace report. Falsify the ledger mechanism if conservation fails, debt is silently forgiven, caps exceed `H`, or a player can spend opponent/other-game credit. Falsify current feasibility if the M649 trace yields negative budgets that routinely suppress search for multiple consecutive own turns or if measured full-decision overruns make useful transfer impossible. Such a failure rejects this ledger specification, not game-level allocation generally.

No statistical test is applicable. Report the observed replay result descriptively; do not infer playing strength, improved work quality, or a general distribution from ten M649 games. Do not inspect/recompute M649 match outcomes for this task. No thresholds may be adjusted after replay. If the feasibility gate passes, a separate preregistration must define a new held-out diagnostic and then a compute-matched strength experiment before any live integration or panel.

## Reproduction

From repository root, after implementation: `mitsake/.venv/Scripts/python.exe -m pytest mitsake/tests/test_game_search_budget.py -q` and `mitsake/.venv/Scripts/python.exe mitsake/scripts/m653_game_budget_replay.py`. Record source/artifact hashes and exact outputs in the M653 result record. Do not commit or alter promotion artifacts.
