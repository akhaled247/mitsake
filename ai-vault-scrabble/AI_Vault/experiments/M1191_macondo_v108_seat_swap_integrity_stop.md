# M1191 integrity stop

The preregistered two-seat plumbing run stopped before either game started. Both Macondo invocations rejected the generated autoplay JSON at byte 1 because PowerShell `Set-Content -Encoding utf8` wrote a UTF-8 BOM; each exited 1 with `invalid value` while parsing config. No custom action, game, or outcome was produced. The development seed `118500605` remains unused for gameplay and is not an official match seed. No retry or inference is permitted under M1191. A new diagnostic must use a new development seed and BOM-free config serialization.
