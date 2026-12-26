# M1408 preregistration — production principal-variation ordering for exact W/D/L

## Hypothesis

M1407 found the production 6×4 move was exactly W/D/L-optimal on 59/62 jointly proved roots, but exact root search completed only 90/300 at 100 ms. Putting that public-information production move first in the exact solver's root order should preserve the full legal search and improve proof completion, especially when the move itself proves a win. This is a search-order experiment, not a selective-search change.

## Implementation and fresh comparison

Add an opt-in `preferred_move` argument to native bounded alpha-beta W/D/L solving. Default remains absent and current mode-2 ordering remains unchanged. After complete legal root generation and the existing mode-2 ordering, stable-promote the matching preferred legal move to index zero; retain every other root and all bounds/semantics. Reject invalid root-order values. Add focused native coverage for legal preferred-action promotion and unchanged fallback when no preferred key matches.

On 300 fresh M1122-style local first bag-empty roots from seeds 140810001–140810300, with 7–14 combined rack tiles, first obtain the production SearchAgent 6×4 move under its 2,000 ms decision cap. Run ordinary mode-2 exact W/D/L and preferred-first mode-2 on identical root states, each with 100 ms and max 14 tiles. Alternate invocation order by seed parity. Do not serialize states or moves. Record eligibility, proof status/category, nodes and elapsed time, and verify category equality whenever both calls complete.

## Advance rule

Advance only if at least 20 roots are eligible, preferred-first completion improves by at least 0.10 absolute over ordinary mode 2, and all shared completed proofs agree. This supports a separately registered root-order decision-value test; no production default, external strength claim or champion promotion follows.

## Integrity

No root is removed and no time/node budget changes. Fresh local seeds are disjoint from M1407 and all benchmark seed blocks. Keep NWL23 local. Freeze changed Rust/Python code, native binary, protocol, model-independent dependencies and lexicon before smoke/main runs. Main data contains only aggregate proof telemetry and no positions, actions or tile assignments.
