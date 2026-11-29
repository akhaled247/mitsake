# M797 disposition: fixed greedy generator produced no one-bag positions

**Status:** position-stratum feasibility failure; no M797 search arm ran. The cross-world TT hypothesis is untested, not rejected.

## Frozen run

- The preregistered NWL23 GreedyAgent-vs-GreedyAgent generator completed its eight fixed local diagnostic games on seeds 7970001-7970008.
- It captured 0/8 decision states with exactly one tile remaining in the bag. Each game ended before the capture condition was observed. The runner froze the empty position file before any search call.
- Search calls: 0. Macondo invocations: 0. Official match seeds reserved: 0. No outcomes, move values, or strength data were evaluated.
- The exact source/lexicon freeze and empty position file are `M-797_peg1_shared_tt_freeze.json` and `M-797_peg1_shared_tt_positions.json`; the one-shot runner result is `M-797_peg1_shared_tt_pilot.json` with `CAPTURE_INCOMPLETE`.

## Interpretation

The fixed greedy generator did not reach the rare one-bag stratum in this eight-game sample. This is a data-generation feasibility failure, not evidence for or against cross-world transposition reuse. Do not rerun, add replacement seeds, or rewrite the frozen M797 artifacts. Local seeds 7970001-7970008 are retired and are not official competition seeds.

The outcome changes the next step: use a new, explicitly registered legal-state generation mechanism that increases one-bag coverage, rather than merely extending this fixed seed range. A targeted generator must preserve full tile invariants and record that the sampled policy distribution is diagnostic-only. Any later TT result remains mechanism evidence; strength still requires fresh competitive data on a suitable host.

Reproduction command (will refuse to overwrite the frozen files): from `mitsake/`, `.\\.venv\\Scripts\\python.exe scripts\\m797_peg1_shared_tt_pilot.py`. Freeze was created 2026-11-22 UTC; no source code or production default was changed by the run.
