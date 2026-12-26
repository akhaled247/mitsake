# M1462: opt-in canonical unseen ordering implementation

**Implementation/verification only; no default change or strength claim.**

M1461 showed default champion choices change when equivalent public views have
different `unseen` Counter insertion order (41/60 M1372 public views; 10/60
fresh live games). Added a new opt-in runtime module
`mitsake/scrabble_engine/m1462_canonical_unseen.py` that, only when explicitly
installed, canonicalizes unseen keys by sorted order at the native depth-1/depth-2
search boundary and Python `_sample_tiles` boundary, with explicit restore.
No existing frozen/shared source file was modified; default behavior is
unchanged while not installed.

Focused discrimination test
`mitsake/tests/test_m1462_canonical_unseen.py` uses the fixed Game seed-6
fixture: raw live vs sorted unseen order select different actions; after
install both select the same action; repeated install/restore is idempotent and
restores original function objects and default behavior. Result: **1 passed**
(`pytest mitsake/tests/test_m1462_canonical_unseen.py -q`).

Next: build a fresh outcome-blind public-view/terminal screen or panel wrapper
using this explicit runtime module to determine whether canonical unseen ordering
is performance-neutral or a correctness/adoption candidate; do not change
champion defaults without preregistered evidence and the adoption gate.
