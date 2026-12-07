# 2026-12-06 native depth-two call-site profile

## Purpose

Resolve the opening-cap timing attribution before proposing another search or move-generation change. The earlier one-off report assigned 1.305614s to one native `generate_plays_best` reply. This checkpoint profiles the actual calls inside the exact Rust opening-cap test setup.

## Method and scope

- Local fixture: `AI_Vault/experiments/sample_opening.json`; local NWL23 only.
- Search settings copied from `mitsake/tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening_rust`: deterministic test RNG seed 11, 4 candidates, 2 trials, depth 2, 1,200ms cap, exact endgame disabled; unspecified settings remain `SearchAgent` defaults.
- Added an opt-in one-shot capture for the first depth-two opponent reply and first own response. Disabled search follows ordinary `generate_plays_best`; profile clocks/node counts run only while the capture is armed.
- The script reruns ordinary `scrabble_native.best_play` on each captured board/rack/cross-mask input and checks exact best-move and legal-count equality.
- Command: `mitsake/.venv/Scripts/python.exe scripts/profile_generate_plays_best_opening_reply.py --skip-standalone-microcase` from `mitsake/`.
- No official seed was reserved or invoked. Seed 11 is the fixed test RNG seed; the opening fixture also contains a historical stored seed. No match, network access, NWL23 transfer, or benchmark was run.

## Observations

- First opponent reply: total 2.0055ms; dedup key construction/lookup/insertion 0.3881ms; placement scoring 0.4825ms; remaining walk 1.0789ms; 8,371 walk-node visits; 564 legal plays.
- First own response: total 0.8263ms; dedup 0.1277ms; placement scoring 0.1864ms; remaining walk 0.4738ms; 3,620 visits; 236 legal plays.
- Both captured best moves and counts matched the ordinary API.
- Instrumented whole search completed 8/8 trials without a cap hit. Native search call: 66.884ms; aggregate opponent reply generation: 19.873ms; aggregate own response generation: 37.926ms; cap-meter elapsed: 61.739ms.
- In the first cold run, `SearchAgent` reported 1,417.308ms rollout elapsed and 1,417.410ms full decision wall while the native call took 66.884ms. A follow-up timed `_ensure_trie(lexicon)` explicitly before `choose`: cold ensure took 1,326.501ms; after warming, `choose` took 46.592ms rollout, 45.873ms native search, and 46.665ms full decision wall, with 8/8 trials and no cap hit. The component profile measured Python `serialize_trie_for_native` at 1,246.718ms for 3,036,662 output bytes, Rust `init_trie` at 34.825ms, and KLV2 sync at 11.419ms; aggregate ensure was 1,292.991ms and component sum 1,292.962ms. A further warm run took 46.764ms `choose`, 45.953ms native search, and no cap hit. This accounts for the earlier cold wall difference and identifies Python serialization as the largest startup component.

## Interpretation

These are single-run, instrumented diagnostics, not benchmark outcomes or stable performance estimates. They do not establish an engine speed improvement. They contradict the claim that one native best-play call takes about 1.3s on this exact test setup; the ~1.3s cold cost is instead in Python trie serialization during `_ensure_trie`, consistent with M-727's prior cold initialization measurement. Determine whether match workers reload the engine per game or reuse a process before proposing a startup-only optimization. Do not use the earlier attribution to justify another move-generation optimization. The default Python opening-cap behavior and its existing tests remain unchanged.

The lifecycle audit found that `benchmarks/benchmark.py` launches one `run_strength_panel.py` child per arm, which launches one `match_eval` process for all games in that arm. `play_series_recorded` creates a fresh `SearchAgent` each game, but the module-global `_TRIE_KEY` and native trie remain in the process. The 1.293s cold cost is therefore amortized across the panel, not paid on every game. Prioritize warm per-decision compute unless a production deployment uses a per-game process.

Full tests after the diagnostic additions: Rust `cargo test` passed 140 tests, 4 ignored. The first invocation failed to initialize embedded Python because the test binary could not locate the standard library; setting `PYTHONHOME` to the interpreter base installation resolved it. Full Mitsake pytest passed 1,623 tests, 1 skipped, in 825.61s.

No algorithm change, benchmark, benchmark seed, commit, promotion, or default change.
