# M1194 integrity stop

The worker smoke failed during setup before the server or Macondo game started. The shell was launched from `mitsake/` but attempted to resolve the script as a repository-root `scripts/` path. No worker, game, action, or outcome was produced. The development seed `118500608` remains unused for gameplay. No retry or inference is permitted under M1194; the next diagnostic must resolve all paths from the engine working directory before invocation.
