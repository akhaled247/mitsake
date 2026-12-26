# M1361 protocol amendment 02 — locally rebuilt runtime and helper preflight

**Stage:** before any M1361 main-arm game; no outcome fields exist. This amendment changes only local runtime preparation and records a helper correctness fix. The 40-game comparison, opponent identity, WESPA/NWL23 rules, clocks, 20-cluster seed block, replay audit, and spread gate are unchanged.

The NWL23 KWG was rebuilt offline from the in-repository `mitsake/lexicons/nwl23.txt` using the locally present Wolges `buildlex` source and converted to the KWG node format consumed by Macondo v0.13.8. Its SHA-256 is `3E74AF981FDD974E107283F686DA0FE4B7EC84AD0D825D444330C338C33B91BA`, matching the repository's previously recorded Macondo NWL23 KWG hash. No network access was used. Macondo v0.13.8 `cmd/shell` was built from the local Go module with `GOPROXY=off` and `GOSUMDB=off`.

The CGP helper's `lexiconFromCGP` incorrectly used `strings.Fields`, which split the fifth CGP field's opcode parameters and silently fell back to the default lexicon. It now uses `strings.SplitN(..., 5)`, matching Macondo's CGP parser; focused Go tests pass. This is a helper parser correction, not a bot-policy change.

An isolated correctly formatted NWL23 CGP smoke reached `LEVEL1_COMMON_WORD_BOT`, but the bot logged `could-not-load-cwl` because Macondo's common-word policy requires `ECWL.kwg`. No ECWL graph or source list is present in the local authorized assets. The smoke returned PASS and is an activation failure. Do not create an approximate ECWL list or treat this as an opponent comparison. No match started, no seed was used, and no result was read. Main block 20303086–20303105 remains `RESERVED_NOT_INVOKED`.

**Disposition remains preflight stop.** The local ladder rung is unavailable until the exact pinned ECWL asset is present through an authorized local source. Main comparison criteria are unchanged and not evaluated.

A separate activation smoke with the same locally rebuilt NWL23 graph and corrected helper, using `HASTY_BOT` (which does not require ECWL), returned `8C STEARIN`; `STEARIN` is present in the local NWL23 source. This confirms the graph loads and generates a legal NWL23 move. It does not validate or substitute for `LEVEL1_COMMON_WORD_BOT`, whose exact ECWL dependency is still missing.
