# 2026-11-19 M738 disposition / M739 route

## Current objective and guardrails

Continue the NWL23 Macondo elite research objective. Champion remains `champion-guarded-legacy-depth1`; production defaults, champion registry, Macondo ladder, and promotion gates are unchanged. Next fresh Macondo seed is 20296938. Preserve all pre-existing dirty/untracked work; no commits or pushes.

`docs/spec/RESEARCH-DIVERSITY-POLICY.md` applies. M737 was the second Search-structure experiment. M738 was an infrastructure-only failure that did not evaluate its QD decision mechanism, so it did not reset/advance the substantive family streak. The next substantive route must differ from Search.

## M738 disposition

Tier 1 passed 16 focused tests. Tier 2 fresh seed 7380021 passed exact two-decision feasibility and independent physical-index parity: 8 hidden worlds, 34,160 expansions, 29.703 seconds; exact values were not retained. The original fixture frame 7380001-7380020 is retired due a missing `unseen` adapter field before exact evaluation.

The source frame 7380201-7381400 passed the preflight collision and freeze audit, was reserved once, and was invoked. After 623 complete random-vs-random games the collector had recorded 64 eligible bag-1 roots and 51 bag-2 roots. Its code failed to stop capturing after a stratum reached 40 while waiting for the other; exact 40/40 quota could no longer be formed. The full frame is retired with no replacement. No public roots/cohort were written; no pilot or exact scoring occurred; no Macondo seed or strength result exists. Do not use this event trace as algorithm training data or as a basis to alter the M738 quota. Full record: `experiments/M-738_disposition.md`.

## M739 selected route

The three-family slate `experiments/M-739_post_disposition_three_family_slate.md` selects Opponent action/reply policy: cross-fitted conditional opponent move choice under sampled racks. This is distinct from M673's worst-case selector and M704's fixed phase-temperature maps, though adjacent to M615's finite stationary-type mixture and the unadjudicated M729 panel; the implementation must show a substantive mechanism distinction and may not use their old data. The route is selected but not yet preregistered.

Next steps: inspect exact mechanisms/limitations in M615, M673, M704, M729 and the required opponent-action data paths; formulate a fresh-data response-choice model and leakage-safe training/evaluation; create a seed-free legal-action/calibration fixture and falsifier; preregister before source/target seeds. If labels cannot be reconstructed without hidden-rack leakage, return to slate candidate B (learned score-state value model). Candidate C (valid paired-world anytime best-arm allocation) remains lower priority because M674 was evidence-against for its frozen rule and M737 missed the hard decision clock.

## Reproduction and exact continuation

- M738 focused tests: from `mitsake`, `.venv/Scripts/python.exe -m pytest tests/test_m738_qd.py tests/test_m675_information_set.py -q` -> 16 passed.
- M738 Tier 2 artifact: `experiments/M-738_tier2_fixture_v02.json`.
- M738 source retirement: `experiments/M-738_source_retirement.json`, `M-738_source_reservation.json`, `M-738_source_collection_events.jsonl`.
- Do not invoke the M738 source collector again. Do not use 7380201-7381400 or any earlier M675/M697/M705/M727/M729/M735/M737 data.

