# M612 fixed-slot descriptor-cell root support

**Classification:** corrected complete-cohort development diagnostic; mechanism gate failed. No strength inference.

M612 tested whether selecting the best equity move from each occupied score/leave-swing cell could improve Macondo action coverage within exactly 12 root slots. The first analysis omitted two low-branch positions contrary to the preregistration; that artifact is retained as invalid. A frozen correction included all 237 uniquely replayed Macondo plays and kept the registered bins, metrics, and thresholds unchanged.

## Corrected result

| Metric | Descriptor cells | E4+S8 | Old maximin top 12 |
| --- | ---: | ---: | ---: |
| Actual Macondo action coverage | 32.49% | 53.59% | 44.73% |
| Mean T4 softmax mass retained | 48.41% | 69.95% | — |
| Mean exact one-ply equity regret | 0.00 | 0.00 | 0.00 |
| Mean selector runtime | 20.79 ms | 24.86 ms | 103.72 ms |

Primary game-equal coverage change was **-21.57 percentage points** (descriptor cells minus E4+S8; game-cluster bootstrap 95% CI **[-27.05, -16.39]pp**). The registered requirement was at least +2pp with lower endpoint above zero, so the support hypothesis is falsified on this development cohort. Equity-regret and selector-runtime gates passed; legality, deduplication, and the 12-root cap passed. The method preserved the top-equity action but lost many observed Macondo choices.

Retire this fixed score/leave-cell map unchanged. Do not tune bins on M565. This result does not establish a strength loss because it is action-support evidence on a reused development cohort.

## Integrity correction and artifacts

- Preregistration: `M-612_descriptor_cell_root_support_preregistration.md`
- Runtime amendment: `M-612_preregistration_amendment_runtime_gate.md`
- Data-inclusion amendment: `M-612_data_inclusion_correction_amendment.md`
- Original invalid 235-position output: `M-612_descriptor_cell_root_support_results.json`
- Corrected freeze/output: `M-612_correction_freeze.json`, `M-612_corrected_results.json`
- Original input freeze: `M-612_inputs_freeze.json`
- Runners: `mitsake/scripts/m612_*`
- Family: **Root candidate generation and action support** (primary; no secondary family). This starts a new family streak at 1 after four consecutive belief-state experiments. No product/default/champion/promotion change.

The next experiment has not been preregistered. The existing diversity slate's next strongest candidate is **Search structure and endgame solving**; a new preregistration must establish a materially distinct mechanism from the prior exact-tail feasibility failures and use its own falsifiable diagnostic.

