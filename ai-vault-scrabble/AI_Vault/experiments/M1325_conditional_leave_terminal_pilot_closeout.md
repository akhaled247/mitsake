# M1325 — conditional leave evaluator terminal-value pilot closeout

**Closed at the registered activation gate; no terminal outcomes and no value inference.** The exact M1325 estimator was trained from 60,000 full racks on 12 disjoint max-score boards. It retained 28,712 leave estimates with the frozen minimum support of 20; unsupported leaves used the portable fallback. On 16 fresh evaluation roots, the census changed 2 actions (12.5%), below the required 4. No hidden worlds or terminal rollouts were generated.

The candidate is too inactive to justify terminal simulation under the registered protocol. Do not retune its support floor, sample count, or leaf sizes on these roots. The experiment did not read KLV2 values, persisted no leave keys/values, used no actual hidden rack or bag, and makes no strength claim. Its total wall time was 250.76 seconds. A single-root preflight smoke confirmed portable-fallback action identity and native legality.

Evidence: `M1325_conditional_leave_terminal_pilot_preregistration.md`, aggregate `M1325_conditional_leave_terminal_pilot_summary.json`, and `mitsake/scripts/m1325_conditional_leave_terminal_pilot.py`. Source and configuration hashes are in the summary. All NWL23-derived values and internal root states remained local.
