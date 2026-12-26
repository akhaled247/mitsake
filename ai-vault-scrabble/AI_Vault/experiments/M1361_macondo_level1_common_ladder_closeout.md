# M1361 closeout — ladder rung unavailable in local pinned assets

**Disposition: preflight stop; no game or strength inference.** The preregistered v0.13.8 `LEVEL1_COMMON_WORD_BOT` comparison did not start. The local `.tools/macondo-v0.13.8` package contains only `NWL23.klv2`; it has neither `macondo.exe` nor the NWL23 KWG required by its CGP helper. The EX-043 runner therefore rejected the smoke before game launch. Seed 20303085 remains `INVOKED_RETIRED` under the registry's existing one-shot disposition; the 20-cluster main block 20303086–20303105 remains `RESERVED_NOT_INVOKED` and no arm ran.

A temporary v1.0.8 helper was built from the locally cached Go module to check whether the current Macondo runtime could provide the same rung. Its required `LEVEL1_COMMON` mode returned `unsupported-mode commonwords`, so it is not a semantics-preserving substitute. A direct helper probe also invoked Macondo's automatic NWL23 KWG fetch. This violated the local-only NWL23 handling constraint. No local lexicon content was sent; the fetched file was verified by its SHA-256 and removed immediately. No game, seed, or outcome was involved. Do not use this helper path again without a verified local-only implementation and an explicit compatible bot mode.

No result exists for the preregistered comparison, and its spread/WDL gate was not evaluated. No engine code or default changed. The attempted level-1-common route is infeasible with the currently pinned local assets. The earlier available Macondo Zig v1.0.8 `go auto` route remains the supported serious-opponent path for strength work.

Evidence: `M1361_macondo_level1_common_ladder_preregistration.md`, `M1361_source_freeze.json`, seed registry rows 20303085–20303105, and this closeout.

## Amendment 02 — offline asset recovery and final blocker

The exact NWL23 KWG was rebuilt locally from the repository lexicon with the workspace Wolges builder (SHA-256 `3E74AF981FDD974E107283F686DA0FE4B7EC84AD0D825D444330C338C33B91BA`, matching the previously recorded asset hash). The v0.13.8 Macondo shell was built offline from the cached module. The CGP helper's lexicon opcode parser was fixed to preserve the fifth CGP field and its focused Go tests passed. A valid local helper smoke then reached `LEVEL1_COMMON_WORD_BOT` but emitted `could-not-load-cwl`: the policy requires `ECWL.kwg`, which is absent from all authorized local assets. It returned PASS, so activation failed. No main games, seed invocation, or outcome analysis occurred. Do not substitute an approximate common-word list. See `M1361_protocol_amendment_02.md`.

Independent data smoke: `HASTY_BOT` with the same corrected helper and generated NWL23 KWG returned `8C STEARIN`, which is present in the local NWL23 source. This validates the local graph/helper path; it does not clear the `LEVEL1_COMMON` rung because its ECWL dependency remains unavailable.
