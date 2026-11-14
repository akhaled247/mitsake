# M-334 preregistration: wide-GADDAG root move generation

**Registered:** 2026-11-07 before new state collection and timing. **Lane:** correctness/performance mechanism only; no strength seeds or panel.

## Hypothesis and mechanism

EX-282 reported 4.16?4.45 seconds in `root_gen_seconds`, but source inspection during M-334 found that this timer encloses the full native depth-2 search FFI call, not only root generation. The legal-list stage therefore needs direct measurement. M-331's 64-bit wide GADDAG is an exact legal-action generator and accelerated all-legal likelihood generation on 1,280 frozen rack worlds. Hypothesis: invoking it for complete root legal move lists reduces list-generation latency without changing any legal action, score, main/formed word, or direction.

This tests the direct move-generation call only. It does not claim that root GADDAG integration will reduce full-search decision time by the same percentage; it does not modify SearchAgent defaults or the Rust search route.

## Data and procedure

Generate 20 fresh local NWL23 games with seeds `333020-333039`, using the deterministic temperature-3 softmax-static-equity agent for both seats. Capture the player-0 rack. From each game select the first opponent-play transition satisfying: reply turn >=8, bag count before reply in 20..60, and the next turn is player0. This yields one midgame board/rack state per game; do not hand-select.

For each state compare existing trie `native_list_plays` with new wrapper `native_list_plays_gaddag` on the same board/rack. Initialize trie and wide GADDAG before timing; record GADDAG build duration and process memory separately. Run one untimed warmup per generator, alternating warmup and timed order across states. Then run three timed paired repetitions per state, alternating which backend runs first; each wrapper includes common Python packing, cross-mask generation, Rust enumeration, scoring, and result conversion.

Compare complete canonical action multisets: normalized placements including blank flags, score, main word, formed words, direction, and coordinates. Preserve all per-state/per-repetition times, legal-action counts, discrepancies, and exceptions.

## Frozen gates

Pass only if all 20 states complete, exact complete-action parity holds on every state and repetition, no exceptions occur, paired median per-state speedup is at least 20%, and treatment p90 latency is no worse than baseline p90. Use the same speed/parity bar as M-331. Report absolute p50/p90/max and build/memory cost. No production default or root-search route changes in this screen.

If the direct screen passes, next implement a separately opt-in root enumerator switch and measure end-to-end root/search timing, deadline overruns, memory, and candidate parity. If it fails, retain the exact enumeration finding and examine phase-sensitive/hybrid root enumeration as a new hypothesis rather than lowering the gate.

## Measurement-source amendment

After M-334 timing completed, source tracing found that EX-282's `root_gen_seconds` surrounds the entire PyO3 `search_choose_depth2` call. The earlier 4.16?4.45s figure was not a root-generator duration; it motivated this test but does not predict direct list-call latency. This amendment changes no M-334 timing procedure, exactness checks, 20% speed gate, or outcomes.

## Falsification and limitations

The hypothesis fails on any action mismatch or if the median/p90 runtime gate fails. A direct list-move speedup does not prove stronger play or full-decision speedup, and the 20 simulated states are a bounded mechanism set, not competitive evidence. GADDAG memory and initialization are part of the engineering cost.

## Reproduction

Generate with `mitsake/scripts/m333_generate_local_states.py --games 20 --first-seed 333020`; run the preregistered M-334 script under the Rust release extension. Save source trace, exact parity/runtime JSON, and results in the AI Vault. No benchmark strength seeds are reserved or consumed.
