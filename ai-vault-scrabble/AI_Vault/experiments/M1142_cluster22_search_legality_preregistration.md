# M1142 cluster22 cold/warm action legality diagnosis

Status: preregistered after the M1141 integrity stop, before rerunning its exact failing public view. M1141 partial timing rows remain excluded.

## Question and frozen input

Determine whether the cluster22 subprocess failure was a pass/exchange fallback, a play absent from regenerated legal roots, or a runner/serialization problem. Use only the exact M1141 frozen fixture with view/action SHA-256 `c3bde0fc57f5d82b0d73470466fc5e996a3810d93caa43ece7a48339035dbce8`. Do not inspect game outcome or hidden tiles.

## Procedure

Run three fresh sequential subprocesses. In each process, load NWL23, regenerate and verify all public legal roots, then run two new SearchAgent instances on the same view with the exact M1141 config and identical seed. For each call persist move kind, notation, placement key, exact legal-root membership, match to the recorded action, complete SearchStats, wall/CPU time, and native binary identity. Do not stop after a non-play; capture both calls and continue all three subprocesses unless the worker crashes or inventory/source integrity fails.

## Decision

Classify the failure as fallback/non-play if returned kind is pass/exchange; illegal placement if a play key is absent from regenerated roots; or harness serialization if the in-memory key is legal but serialized identity disagrees. Report cap/deadline and trial completion alongside the classification. This single-view diagnosis is not a rate or strength claim and does not authorize code changes. A confirmed reproducible invalid action requires a separate scoped correctness fix and route-required focused checks.

No official seeds, matches, default edits, or production source modifications in this diagnostic.
