# M1195 integrity stop

The persistent worker started, but Macondo's custom-engine launcher split the optional client `--trace=<absolute Windows path>` argument; Python rejected the detached path before the first action. The game exited 1 with no successful bridge action. Seed `118500609` is retired for this diagnostic and is not an official match seed. No retry or strength inference is permitted. To continue, move trace writing into the already-running loopback worker and omit the client trace path from Macondo's external argument vector.
