# M1343 preregistration — exact lane reuse opportunity across sibling boards

## Question and limits

Measure whether the six currently supported root actions create naturally repeated exact move-generation lane inputs when evaluated against the same public-consistent hypothetical reply racks. This is an outcome-blind feasibility screen only: no move selection, W/D/L, spread, champion, or strength claim. It does not reopen M1337 or any embargoed result. No cache or production source change is authorized by this screen.

## Data and method

Use the 12 public views selected for M1273 from M1126 traces, which are cluster-separated and exclude the exact M1254/1255 views. Use the existing six-action equity support from `_rank_search_candidates`. For each root action, apply its placements to a copy of the public board. Draw eight common reply-rack samples from public unseen tiles with the existing `diagnostic_shared_trial_racks` routine. For each child board and each shared rack, form exact lane signatures for both orientations and all 15 fixed lines.

Each signature contains generator mode, lexicon digest, rack multiset, lane occupancy bytes (including blanks), all lane anchors, the lane-position cross-check masks, and exact perpendicular contiguous-word bytes for every empty lane square. Premium geometry is fixed by the standard board. Equality compares the complete tuples, not only a digest. A duplicate signature across different sibling child boards is a potential exact lane result reuse. Same-board repeats are not counted as sibling reuse.

Report total eligible lane calls, exact sibling duplicate opportunities, hit fraction, anchor-count-weighted hit fraction, unique exact signatures, and signature-construction wall time. Anchor count is only a coarse work proxy; do not call it saved time. Repeat an independent ordering reversal and verify signatures are invariant. Stop without implementation if exact duplicates or weighted opportunity are too small to plausibly repay cache/signature costs. There is no inferential sampling claim; the 12 views are an existing small development diagnostic.

## Frozen integrity

Only the public view fields required for legal root generation and public unseen distribution may be read. No actual opponent rack or game result may enter signatures or action support. Existing trace/source hashes from M1273 must be preserved. The script and this preregistration are frozen before the first run. Any later reuse prototype requires a separate preregistration, exact parity fixtures, and AB/BA warm end-to-end measurement.
