# DeepSeek V4.1 Flash 1214 reliability evidence register

Accessed 2026-12-26. Purpose: distinguish controlled evaluations, vendor
benchmarks, independent experiments, community anecdotes, and speculation; use
them as risk hypotheses for this project, not as established model-wide failure
rates or direct predictions for OpenCode Go.

## Source register

| Source | Type / date | Observed findings | Limitations / transfer caveats | Operational mitigation |
| --- | --- | --- | --- | --- |
| DeepSeek official model card: https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214 | Vendor benchmark, 2026-12-14 release | Terminal-Bench 4.1: 61.1 vs GPT 6.2 Sol 61.5, Claude Opus 5.5 66.4; Terminal-Bench Science 0.1: 46.5 vs 67.1 / 63.3; THU-ResearchMath: 65.7 vs 86.2 / 81.3; SWE-sweep 13.1; OSWorld 83.3. Recommended context 1M, max_tokens >=256K. | Vendor-selected benchmarks; coding-agent scores obtained in **Claude Code harness**; private math set; not OpenCode Go. Shows relative gaps in science/research-math, not failure rates. | External verification for math/scientific claims; exact small-case oracles; preregistered stats; don't infer quality from coding benchmark alone. |
| DeepSeek release docs: https://api-docs.deepseek.com/updates/ | Vendor docs, 2026-12-14 | Repeats same scores/benchmark note; API/pricing unchanged; API model id `deepseek-flash`. | Vendor self-report; Claude Code harness caveat; API not OpenCode Go. | Same as above; verify local model metadata/pricing separately. |
| Bito independent coding eval: https://bito.ai/blog/deepseek-v4-1-flash-1214-benchmark-vs-claude-opus-sonnet-haiku/ | Independent benchmark blog (not peer reviewed), accessed 2026-12-26 | Overall 76.5% vs Sonnet 5.5 72.3%, Opus 5.5 86.9%; step scores: trace 93.0 vs Opus 93.8; analyze failure 71.5 vs 81.5; plan fix 67.0 vs 81.2; **implement 56.0 vs 83.2**; **audit own work 52.5 vs 80.5**. Beat Haiku on tested work. | Industry blog, finite proprietary test set; exact tasks not fully inspectable; not peer reviewed; harness differs. Step gaps are hypotheses here. | Requirements-to-test matrices; discriminating tests; post-edit verification; independent/fresh-context review focused on implementation and audit. |
| PathGuided Workhorses report: https://pathguided.com/reports/workhorses | Preprint / research report, Dec 21 2026, **not peer reviewed** | Coding benchmark 28 tasks, 3 runs each: DeepSeek Official stock Pi 77.4% (65/84) -> guided 97.6% (82/84), +20.2pp; Isoquant 70.2% -> 92.9%. Review benchmark 14 patches (10 defective/4 clean), 419 runs: DeepSeek Official review 50.0% -> 89.3% (25/28). 80.9% (66/84) guided coding runs ended with fresh-session self-review + bounded repair. Review 420-run test: own profile 70.7%, swapped 75.0%, generic 73.6%; model-specific rules did not beat shared review setup. | Preprint, small 28-task set, provider routes differ (official DeepSeek API, Isoquant; **not OpenCode Go**), Pi Modulator host; profiles use `deepseek/deepseek-flash` / `isoquant/deepseek-v4.1-flash` and max thinking; no universal frontier equivalence; "generic profile delivered zero mid-run nudges" finding means shared protocol/artifacts may matter more than model-specific prompt tuning. | Adopt generic shared review setup, requirements gates, fresh-context review, compact turn-1 facts; avoid bloated static checklists; validate locally, do not claim equivalence. |
| Modulator source: https://github.com/PathGuided/modulator | Apache-2.0 repo, inspected revision `34d29093a195fa739ad651286458b65980e91d4c` | Implements event-driven runtime guidance, tool-call refusal, finish gates (OpenCode 2.6.7), output offloading, profile JSONs, review skills, local records. See `MODULATOR_COMPATIBILITY.md`. | Not installed/authorized as executable plugin here; OpenCode 2.x lacks `isolated_review`; profile routes not OpenCode Go; Node v22.17 < required 22.19; review/witness requires extra billing. | Adapt offline methodologies into project skills/scripts; no plugin activation without explicit authorization. |
| Community Reddit discussions from addendum: `/r/DeepSeek/comments/1ylktu8/...`, `/comments/1yrb3ny/...` | Anecdotal, URLs returned HTTP 403 on audit attempt | Addendum reports community anecdotes: deleted regression tests after execution, unnecessary modifications, reduced maintainability, inconsistent benefit from raising reasoning effort. | Anecdotes, not established rates; inaccessible directly at audit time; cannot verify context/provider/version. Treat as low-confidence hypotheses. | Test discrimination/regression retention gates, diff audit, bounded scope, no automatic max effort; measure local behavior in local benchmark. |
| Official OpenCode docs and installed v2.6.7 | Local/runtime docs | See `docs/research/OPENCODE_CONTEXT_MECHANISMS.md`; OpenCode Go allowance meters; model metadata. | Local implementation verified; provider behavior/version may change. | Local deterministic gates + snapshot monitoring. |

## Risk assessment for Mitsake

1. **Test quality and retention (high relevance):** tests may pass while missing
   defects, or regressions may be deleted/weakened. Mitigation: test-discrimination
   evidence, mutation probes, diff audit, preserve regression tests, one
   `reliability_gate.py` record per closed experiment.
2. **Implementation and self-audit gap (high relevance):** stronger code tracing
   than implementation/audit in independent eval. Mitigation: requirements
   matrices, narrow scope, exact oracles, independent fresh-context review packet,
   adversarial witness, post-edit reruns.
3. **Scientific/mathematical reasoning (high relevance for Scrabble):**
   model-card gaps on research math/science. Mitigation: executable derivations,
   sympy/independent numerical checks, small-case exact solvers, preregistration,
   competing explanations, uncertainty/CI, no post-hoc hypothesis rewriting.
4. **Imperfect-information leakage:** Scrabble decisions can accidentally access
   opponent racks/future tiles/bag order. Mitigation: public-information contract
   tests, differential checks vs reference, explicit leakage checks in record.
5. **Long-horizon reliability / reasoning effort (medium):** community reports
   inconsistent effort gains and context degradation; reasoning retained in
   OpenCode context. Mitigation: compact checkpoint, risk tiers, bounded repair
   loops, local monitoring; do not raise effort blindly.
6. **Tool/recovery reliability (medium):** repeated failing calls, silent error
   hiding, scope creep. Mitigation: event-triggered concise reminders, explicit
   error-state inspection, deterministic scripts, final diff audit.

## Local evidence still needed

Track local failure modes/interventions in `RELIABILITY_RECORDS.md` and run the
small `benchmark_cases.json` suite on held-out variants when comparing workflow
changes. Do not claim frontier-model equivalence without a comparative local
evaluation.
