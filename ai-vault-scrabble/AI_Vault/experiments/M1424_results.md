# M1424 results — margin-indexed pair-value gate

**Disposition: passed local static-suffix gate; no production change.** The corrected M1379 replay reproduced all 1,344 training root hashes and both locked actions under the current native bridge. The fixed ridge fit used 28,224 correlated hypothetical-margin labels, with one total weight per source root; descriptive training RMSE was 0.231.

The 24-root activation pilot changed 8 choices and had mean paired MP delta -0.125; that result was retained but did not enter the registered main estimate. After clock-accounting amendment 01, action/prediction replay was exact and corrected p95/max decision time was 144.5/165.1 ms.

On 1,344 independent fresh roots, the gate changed 412 choices (30.65%). Selected policy vs static rank one W-D-L was 797-10-537 vs 759-8-577. Paired MP delta was +0.02902/root (20,000-cluster-bootstrap 95% CI [+0.01339,+0.04464]); mean spread delta +4.293. Decision p95/max was 142.85/281.83 ms. Mean game-total chooser time was 241.4 ms selected vs 166.0 ms baseline. Root overlap with M1379 training was zero; public-board overlap with 242,236 M1373 training/validation/heldout boards was zero. The registered local gate passed.

This is a local terminal-continuation result, not serious-opponent strength or champion superiority. The comparator is static rank one, and the alternate action comes from the M1373 teacher; transfer to Mitsake's production SearchAgent is untested. Next, evaluate the frozen gate on production SearchAgent vs teacher action pairs on independent roots before any external match or integration.

Artifacts: `M1424_model.json`, `M1424_main_actions_locked.json`, `M1424_main_progress.jsonl`, `M1424_results.json`, pilot artifacts, source freezes v1/v2, amendment 01, and preregistration. Runner: `mitsake/scripts/m1424_margin_indexed_gate.py`.
