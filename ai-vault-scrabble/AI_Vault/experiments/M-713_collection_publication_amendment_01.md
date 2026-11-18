# M713 cohort artifact publication amendment 01

The development cohort collector completed its registered frame search and wrote a complete 20-root `COHORT_FROZEN` payload to its temporary path, then raised `NameError` at final publication because the frozen script referenced `OUT` instead of the already-defined stage-specific `OUTS`. Before any heldout action or value analysis, the development temporary payload's canonical cohort checksum, retry2 freeze linkage, exact quota, and file hash were verified. It was moved byte-for-byte to the registered development cohort path. No values were read or changed as part of recovery.

The collector source and retry2 implementation freeze remain unchanged. For heldout collection only, invoke that same frozen `main()` through the exact command below, setting the missing publication alias to the registered heldout path before calling it. No eligibility, seed, generation, output-content, or stopping logic changes.

```powershell
@'
import sys
from pathlib import Path
sys.path[:0] = [str(Path('mitsake').resolve()), str(Path('mitsake/scripts').resolve())]
import m713_collect_states as collector
collector.OUT = collector.OUTS['heldout']
sys.argv = ['m713_collect_states.py', '--stage', 'heldout']
collector.main()
'@ | & .\mitsake\.venv\Scripts\python.exe -
```

If the wrapper again leaves only a temporary file, apply the same byte-preserving checksum-verified rename; do not rerun either frame. The corrected analyzer and development freeze have already completed before any heldout collection.
