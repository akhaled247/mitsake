# Session 254 - M543 helper diagnostic

M542 partial collection and seed block 20269698-20269702 are retired; no terminal game. Failure began after seven turn records with helper exit 3221225794. The M530 frozen helper hash matched, but M542 had no valid pre-run freeze due a missing-path freeze script error; collection launched because the shell continued.

M543 used a fixed M539 public CGP (no seed). All five independent direct calls using the exact M530 helper succeeded and returned `13F CENTRA.S`; median 3.1s. This rules out general startup incompatibility but does not explain M542. Raw JSON was written before M543's reporter hit a bool/string aggregation TypeError. No calls repeated.

Next M544: reserve fresh seeds 20269703-20269707, exact M530-style collection settings. Create complete prereg/collector, verify all hashes in a single Python orchestration, and launch only after verification succeeds; preserve failing CGP request state if any helper fails. 3600s cap; no retries/replacements. No champion/default changes.
