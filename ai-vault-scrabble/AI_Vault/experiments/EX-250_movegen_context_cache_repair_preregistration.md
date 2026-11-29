# EX-250 preregistration: corrected max-score reply context-cache microbenchmark

## Status and scope

This is a local, synthetic runtime diagnostic of the EX-245 opt-in move-generation context cache after its max-score reply path was wired correctly. It does not use Macondo, NWL23 assets, official match seeds, or EX-245 game data. It cannot establish playing strength, general move-generation speed, or promotion eligibility. The EX-245 treatment screen is not used as a control or outcome.

An unregistered development pilot on the test fixture (`Game.new` seed 0, tiny lexicon) completed 24 paired calls before this preregistration. It showed 64 contexts built and 128 reused per treatment call, 96/96 full depth-2 trials in both arms, identical move selection, and a median cache/control wall ratio of 0.779. Treat that pilot as development evidence only; do not include it in the registered result.

## Hypothesis and mechanism

On repeated depth-2 max-score reply generation, the same post-root board is evaluated against multiple sampled racks. Reusing board-only anchors and lane indexes should lower full decision wall time without changing trial counts or selected actions.

## Frozen comparison

- Candidate count 12, trials 8, serial Rust depth-2, 1,000 ms cap, `equity_score_union`, exact endgame disabled, fixed SearchAgent seed 245.
- Control: context cache off. Treatment: `search_depth2_movegen_context_cache=True`.
- Lexicon: the fixed 12-word test lexicon `AT, TA, AA, ATE, EAT, TEA, HAT, CAT, ACT, THE, HER, HI`.
- Positions: initial public views from `Game.new(lexicon, seed=250001..250032)`; use the same view for both arms. The pilot seed 0 is excluded.
- One warm-up call per arm before measured calls. For each position, collect three paired repetitions; arm order alternates by repetition and position parity. No concurrent workload.
- Record full-decision `perf_counter_ns`, selected move, full and fallback trial counts, cap status, and cache build/reuse counts. Retain raw position/repetition rows.

## Decision criteria and falsifiers

Primary diagnostic: geometric mean of the 32 position-level geometric-mean treatment/control wall ratios. A practically useful local speed signal requires ratio <=0.90 and a position-cluster bootstrap 95% upper bound below 1.00. This is a feasibility threshold only, not a competitive criterion.

Validity requires identical selected moves for every paired call, equal completed full/fallback trials, no cap hit, treatment cache builds >0 and reuses > builds on at least 24/32 positions. Any validity failure stops interpretation. If validity passes but the speed criterion fails, the tested cache layout has no supported useful speedup on this fixture. Even a pass authorizes only a fresh realistic local timing study; no match, strength claim, default change, or champion action follows.

## Reproduction

From `mitsake/` with the existing Python 3.13 environment and Rust extension installed:

```powershell
..\.venv\Scripts\python.exe scripts\ex250_movegen_context_microbench.py --output ..\ai-vault-scrabble\AI_Vault\experiments\EX-250_movegen_context_cache_results.json
```

The result JSON records interpreter/platform, position seeds, protocol settings, all paired observations, and the one-shot summary. No official seed ledger entries are consumed.

## Pre-run amendment 01 (2026-11-23)

The first exact command stopped before imports because direct script execution places `scripts/` rather than the project root on `sys.path`. No fixture, position, or measured call ran. The runner now explicitly adds its repository parent to `sys.path`; the corrected source is frozen as v02 before any registered data collection. No protocol or criteria changed.
