# M1180 closeout: independent MAGPIE public exchange-count validation

**CLOSED / NO ADVANCE.** On 83 eligible MAGPIE exchanges across 37 seat-swapped M1088 seed clusters (clusters 20301724–20301760), the fixed count-only posterior changed rack log score by **−0.00417 nats/exchange**; seed-cluster bootstrap 95% CI **[−0.02560,+0.01885]**. Seat means were −0.01617 and +0.01400. The interval crosses zero, so the preregistered root-transfer advance condition failed.

The model uses only the public exchange count and integrates over tile identities. It provides no predictive gain over a uniform unseen-rack prior on this independent MAGPIE dataset. This validates neither move selection nor playing strength. M1179's near-zero Quackle development result and M1180's held-out MAGPIE result both argue against integrating the uniform-distinct-action count model. A learned exchange-size policy would require a distinct prospective hypothesis and independent evidence.

The first three seed clusters were excluded because exact exchange strings were surfaced during schema checking. The remaining 83 event scores use only counts as model input. The independent audit verified the M1088 progress hash, replayed the cluster interval exactly, and directly matched the exact count-posterior probability on one enumerable small-support event; focused miniature physical-oracle tests cover the general exact calculation.

No matches, seeds, engine defaults, or champion settings changed. Artifacts: `M1180_magpie_public_exchange_count_logscore_preregistration.md`, `M1180_magpie_public_exchange_count_logscore_diagnostic.py`, `M1180_magpie_public_exchange_count_logscore_results.json`, and `M1180_integrity_audit.json`.
