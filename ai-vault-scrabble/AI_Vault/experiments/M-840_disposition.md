# M840 disposition: exact posterior passed; predictive gate failed

**Primary family:** Belief state and rack inference. **Disposition:** mechanism implementation correct under the registered model; no useful Brier improvement at the registered 5% threshold.

## Findings

The persistent latent-type posterior matched an independent physical-tile-index posterior exactly for all 194 unique pool/evidence/model combinations from the 144 preregistered synthetic episodes. The one-observation persistent/reset null was exact. Total runtime was 22.46s, below the 60s cap.

The primary gate failed: pooled Brier reduction was **0.0435%**, versus the required 5%. Persistent type had lower Brier in two of three pools, but pool 2 tied. Mean posterior probability of the true type was 0.5176. The evidence supports the conclusion that this exact pair of exchange heuristics does not provide enough type-identifying signal in these pools to materially improve current-rack inference.

An exact post-run audit of the frozen policy rules showed preferred actions differ on prior rack mass 2/15, 29/120, and 0 across pools 0-2. Pool 2 has only unique-face racks, on which both heuristics select the same preferred single-tile exchange. This is an explanatory descriptor, not grounds to change M840 or reuse its observations. Do not tune policy types or pool composition on this frame.

## Interpretation

This is not a general rejection of persistent latent opponent types. The implementation/oracle is verified; the predictive claim is rejected for the registered synthetic model and distribution. The main weakness was the experiment's low behavioral separation, rather than an exact-inference defect. M836 remains invalid and was not used. No Scrabble game data, NWL23, Macondo, official seeds, or strength outcomes were evaluated.

## Artifacts and reproduction

- Slate/preregistration: `M-840_research_slate.md`, `M-840_persistent_exchange_type_preregistration.md`, amendment 01.
- Implementation: `mitsake/scrabble_engine/m840_latent_exchange_policy.py`, `mitsake/scrabble_engine/m840_physical_oracle.py`, `mitsake/scripts/m840_persistent_exchange_type.py`.
- Focused tests: 4 passed before freeze. Formal preflight confirms exact physical-oracle parity and one-observation null without touching episode seeds.
- Frozen seeds 8400001-8400144 are consumed. Reproduce once with `.venv/Scripts/python.exe scripts/m840_persistent_exchange_type.py` from `mitsake/`; never treat reruns as new evidence or retune on these episodes.
- Result summary/raw rows: `M-840_results.md`, `M-840_results.json`; source/preflight hashes: `M-840_source_freeze.json`, `M-840_preflight.json`, `M-840_manifest.json`.

No production integration, strength claim, champion/default change, or promotion follows.

## Transition-semantics audit correction

An audit against live `Game._exchange` found that the exact posterior, physical-instance oracle, and episode generator all added returned tiles before the redraw. Live Mitsake draws from the pre-exchange bag and returns exchanged tiles afterward. The historical synthetic results and consumed episodes therefore describe the coded return-before-draw process only; they do not validate transfer to Scrabble's live exchange transition. The posterior, oracle, and generator now use draw-before-return semantics, with a forced-tile regression and the existing exact multi-exchange oracle comparison passing. The frozen historical results are preserved and are not reinterpreted as fresh evidence.
