# M1343 closeout — sibling lane reuse opportunity

**Result: strong exact-input reuse opportunity; proceed to a native cache prototype, with no strength inference.** Across 12 public roots, six supported root actions, and eight shared public-consistent reply racks per root, 7,800 of 14,544 eligible lane calls had a signature already observed on a different sibling board (53.63%). Anchor-count-weighted opportunity was 32,456/63,728 (50.93%). Reversing sibling order reproduced every root's hit count. This is opportunity, not measured saved CPU or speed.

The exact signature includes lane bytes and blank flags, anchors, rack multiset, cross-check masks, perpendicular contiguous-word bytes, orientation, fixed lane, mode, and lexicon digest. Full tuple equality is used. Signature construction took 519.0 ms in this Python diagnostic; that is not a native implementation cost and does not include mask packing. The screen therefore supports a bounded native prototype, but only an AB/BA end-to-end comparison can establish a performance gain. No engine behavior or champion default changed.

Inputs were 12 M1273-selected public M1126 views, with M1254/1255 exact views excluded. Existing trace hashes and source hashes are recorded in `M1343_sibling_lane_reuse_preflight.json`. No hidden opponent rack or result was used.
