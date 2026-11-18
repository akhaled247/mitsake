# M664 synthetic CPU training feasibility

**Date:** 2026-11-16  
**Status:** one-step synthetic diagnostic; infrastructure-only, no family-streak effect.  
**Data:** generated tensors only. No M658 rows, Macondo outcomes, or fresh game data were read.

The local venv has Python 3.13.14, PyTorch 2.13.0+cpu, NumPy 2.5.2, no CUDA device, and 9.24 GB free physical memory at the preflight check. A single batch-size-256 forward/backward/AdamW update through the frozen M659 factorized model and M664 observed-action scorer completed in 4.746s with finite loss and 394,637,312 bytes process RSS afterward. The preregistered three initializations × ten epochs × 10,000 rows imply about 1,200 optimizer steps, or 5,696 seconds if each step matched this synthetic measurement. Validation evaluation and data preparation are not included, so this is only a feasibility projection; the 14,400-second total cap remains binding.

No training-size, architecture, optimizer, epoch, or acceptance-gate change follows from this one-step check. The result makes local CPU execution plausible and removes the Colab service as an M664 blocker. Retain the fixed method and diagnose actual cap behavior from the preregistered run.

Raw machine-readable result: `M-664_cpu_training_feasibility.json`.
