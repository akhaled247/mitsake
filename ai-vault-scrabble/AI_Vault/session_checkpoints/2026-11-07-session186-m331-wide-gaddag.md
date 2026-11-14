# Session 186 — M-331 wide-GADDAG screen

M-331 replaced M-330's 22-bit KWG-format bottleneck with an isolated GADDAG-only 64-bit node representation. Existing Macondo `.kwg` loading and `list_plays_kwg` API remain on the original `Kwg`; the experimental index has a separate static and APIs.

The full filtered NWL23 lexicon (196,601 words) built 4,663,380 nodes in 2.14 seconds. OS `GetProcessMemoryInfo` reported peak process working set 495,513,600 bytes (472.5 MiB), including Python, lexicon, trie and index; peak pagefile/commit was 552.3 MiB. Full capacity bound passed.

On the frozen M-315 trace (SHA-256 `21dea097a30e2cd3ce447b78f389ed3b4c3d6fc483da8776d5f8c85298f1ee14`), all 20 states ×64 racks completed. Native set comparison confirmed complete legal action identity, placements, scores, main word, formed words, and direction for all 1,280 rack worlds. Probability/posterior parity passed; maximum absolute likelihood probability error was `2.66e-15`. Paired control/treatment native median was 219.4/124.8 ms (34.4% faster), p90 2,063.0/1,282.4 ms. The registered >=20% median speed gate and no-p90-regression gate passed.

Release native build and `pytest mitsake/tests/test_m330_gaddag.py -q` passed; `cargo check` passed. Artifacts: [M-331 result](../experiments/M-331_wide-gaddag_results.md), [timing/parity JSON](../experiments/M-331_wide_gaddag_screen.json), [build/memory JSON](../experiments/M-331_gaddag_build_probe.json), and [preregistration](../experiments/M-331_wide-gaddag_preregistration.md).

No strength seeds used. Next fresh seed remains `20266249`. Champion, defaults, and EX-182 promotion court remain unchanged.

**Continuation:** M-332 is preregistered as a reused-data diagnostic: test 64/96/128 posterior particles with GADDAG-backed likelihood, measuring cost, ESS, posterior distance, and complete SearchAgent root-action agreement on those same 20 M-315 states. Do not infer strength from this cohort; use it to decide whether to register a fresh-seed strength screen.
