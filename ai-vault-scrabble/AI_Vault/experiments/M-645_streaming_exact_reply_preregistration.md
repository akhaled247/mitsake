# M645: streaming exact best-equity reply feasibility

**Primary classification:** Runtime, correctness, and measurement infrastructure. No strategy or strength claim.

## Hypothesis

M644 showed native rank-one sorting is exact but only 1.21x faster because it still materializes and sorts the full legal move vector. The native move generator has a separate `generate_plays_best_static_equity` scan that tracks the current best while traversing legal moves. Hypothesis: this streaming exact argmax returns the same best move and static-equity value as full Python legal enumeration, while achieving at least 5x median runtime speedup over full native listing plus Python equity.

## Frozen fixture and procedure

- Generate 12 fresh NWL23 legal board/reply-rack fixtures, one from each seed **64510001-64510012**. Use the fixed top-eight-equity randomized game policy through ply 8; choose the highest-equity legal play to form the reply board; sample a seven-tile response rack without replacement from the public unseen multiset using per-seed streams rooted at **64520001**.
- Store only reply board, sampled reply rack, seed, ply, and lexicon identity. Do not load M643/M644 outcomes or fixtures during M645 fixture generation. No hidden rack or bag order is saved.
- Freeze fixture bytes, Rust/Python sources, native binary, and runtime before evaluation.
- Correctness reference: independently enumerate Python legal replies and compute Python `equity`; compare the complete Python identity set to native `native_list_plays`; select by `(equity, score, tie_key)`.
- Treatment: `native_best_play_static_equity`. Compare full move identity and Python-recomputed equity to the reference on every fixture.
- Timing: one warm-up then five alternating paired measurements per fixture. Baseline is native full legal listing plus Python equity argmax. Treatment is only the native streaming best-equity call. Primary runtime result is the median of the 12 fixture-level paired median ratios.

## Gates

- Exact action identity, equity parity, and Python/Rust legal identity parity on all 12 fixtures.
- At least 5.0x median runtime speedup; all calls complete under the 900-second hard cap.
- If both gates pass, a fresh M646 preregistration may test the unchanged M643 protected-core Pareto-fringe mechanism against the exact streaming oracle on new local seeds. If either fails, retain the M643 hypothesis as unadjudicated and search for another exact accelerator; no approximate oracle substitution.
- No M643/M644 outcomes or seeds used to tune or select fixtures. No Macondo seed use or production/default/champion change.

## Reproduction and resource

Reserve state seeds **64510001-64510012**, rack sampling root **64520001**, and a 900-second total cap. No retries, replacements, pooling, or seed reuse. Commands will be included in the implementation freeze before evaluation.
