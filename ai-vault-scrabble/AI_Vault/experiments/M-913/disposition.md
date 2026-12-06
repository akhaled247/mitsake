# M913 disposition

**Status: stopped on runtime failure; no outcome analysis.**

Seed 20297672 completed both arms and passed the frozen integrity checks, including paired rack/bag fingerprints and root-list parity. Seed 20297673 invoked the adaptive arm successfully, then the cloud executor disconnected during the control arm. On recovery, the treatment arm panel and process record existed with return code 0; the control panel and process record were absent, and no runner process remained. This confirms an incomplete pair.

The preregistration requires stopping at the first runtime failure and bars retries/replacements. Seed 20297673 is retired as partial, seeds 20297674-20297683 are retired unused, and only one cluster is valid. The one completed cluster is far below the registered 12-cluster analysis requirement. Raw outputs are preserved; game outcomes were not inspected or analyzed. No result about six-ply strength or efficiency can be inferred, and no production promotion is authorized.
