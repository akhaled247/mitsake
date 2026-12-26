# M1461: unseen Counter-order public-state dependence (outcome-blind diagnostic)

**CLOSED / INTEGRITY DEFECT DEMONSTRATED / NO STRENGTH INFERENCE.**

`Game.public_view` builds `unseen` by iterating the hidden opponent rack and bag,
so the Python `Counter` key insertion order encodes hidden rack/bag order.
Native search converts `view.unseen.items()` without sorting, and Python
`_sample_tiles` also iterates insertion order. With the same public board, rack,
unseen counts, and SearchAgent seed, permuting only `unseen` key order can
change the champion's selected action.

## Evidence

- On 60 outcome-blind M1372 public views (only `public_view_before` fields),
  sorted vs reversed and sorted vs descending Counter order produced different
  champion actions on **41/60 (68.3%)** roots each; timing was similar (means
  ~55–66 ms).
- On 60 fresh local games (GreedyAgent 3-ply prefix; seeds 914610001+), the live
  `Game.public_view` Counter order vs the same view with sorted Counter keys
  changed the default champion action on **10/60 (16.7%)** games.
- No outcome or hidden rack field was read; this is a public-state determinism /
  imperfection-information integrity defect, not a playing-strength result.
  It does not establish statistical exploitation of hidden order (an overlap
  probe showed no simple sample/rack correlation), but a reproducible engine
  must produce the same decision for equivalent public states.

## Required redirect

Canonicalize `unseen` key order (e.g., sorted keys, explicit `?` policy) at the
public-view/search boundary and add invariance tests across equivalent Counter
insertion orders. Because this changes champion sampling for a fixed game seed,
it requires a separately preregistered correctness/strength comparison before
promoting any default change; no default or source change was made here.

Evidence: `M1461_unseen_order_diagnostic.json`; runner
`mitsake/scripts/m1461_unseen_order_diagnostic.py`.
