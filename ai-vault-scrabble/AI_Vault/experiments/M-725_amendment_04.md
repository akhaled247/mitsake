# M725 amendment 04: independent pre-score collection audit

**Recorded after collection completed but before opening move-score outcomes or calculating profile likelihoods.** Add an independent verifier that reads only the frozen collection manifest and each panel's protocol metadata: profile identity, Macondo version, NWL23 label, truncation/terminal status, exact seed coverage, and panel/turn-file hashes. It does not read score summaries or action choices from the panel JSON, and does not inspect turn-row labels.

This is an additional integrity gate implementing the already registered requirements; it does not change the cohort, support floor, model, likelihood computation, bootstrap, or advancement thresholds. The verifier source and output hash are recorded in its audit artifact. Any failure stops before the registered one-shot scorer is invoked. The registered scorer remains frozen at `M-725_implementation_freeze.json`.
