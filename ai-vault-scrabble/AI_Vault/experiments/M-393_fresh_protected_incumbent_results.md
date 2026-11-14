# M-393 ? invalid before integrity audit

M-393 is **invalid because the required implementation freeze was missing when collection began**. The collection command was stopped. The partial public trace contains five rows from seed `20266859`, game index 0; no complete panel result exists. M-310 was not run, no roots were selected, and no fixed-world evaluator calls or regret analysis were performed.

Retire all seeds `20266859-20266898`; do not retry or replace them. The partial trace is preserved for provenance only. The preregistered protected-incumbent hypothesis remains untested. Register a new experiment on a new fresh seed block and verify the implementation freeze exists before launching any collection command.

See `M-393_fresh_protected_incumbent_results.json` for artifact hashes and exact disposition.
