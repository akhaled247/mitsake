# M1082 MAGPIE local route preflight

**Status:** opponent executable and bounded search verified locally; game adapter and fresh feasibility pair not ready. No seed reserved or invoked. M1038 remains held.

## Pinned source and data

- Official MAGPIE release v0.2.0, source tag commit `ee66d1627a30082281916c3d7d90c05f67689d8f`, GPL-3.0. The official Windows x64 release SHA-256 is `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c` and matched the local executable.
- Source checkout, executable, and constructed data are under ignored `.tools/magpie-source-v0.2.0/` and `.tools/magpie-v0.2.0/`. No source build was attempted because WSL lacks the compiler/build dependencies and noninteractive package installation requires a password.
- The data tree uses only local NWL23 `NWL23.kwg`/`NWL23.klv2` and the existing English tile distribution. No MAGPIE data bundle, restricted lexicon, or external service was used. A small local win-percentage table was generated from 20 MAGPIE self-play games (two recorder samples: 180 and 268 positions); its sparse estimates are suitable only to exercise the simulator, not as a quality asset.

## Seedless checks

- Ordinary opening, rack `AEINRST`: MAGPIE ranked `8C RETAINS` first after 336 completed iterations in 0.51 s against a 0.50 s limit. Mitsake's NWL23 move generator independently contained that placement as legal. A repeated run completed 434 iterations at 0.50 s.
- Late public board, rack `BFQRTTV`: MAGPIE returned `11K B(O)RT` after 1,614 iterations at the 0.50 s cap. The captured through-tile form parsed through Mitsake's move parser as a legal 12-point play with three new placements.
- A pass-only plumbing probe returned `pass` after 500 iterations / 0.23 s, but its board was synthetically altered from a source test fixture to fit the rack counts. It is not a valid reachable position and does not satisfy pass-preflight.
- Outer CLI time, full-game cumulative actor clocks, public-view reconstruction, action application in a complete game, and seat-swapped durability remain unverified. The CLI exposes rank output, iteration count, and elapsed search time; that alone is not a clocked game adapter.

## Decision and next

Do not register seed 20301638 yet. MAGPIE is not blocked by installation dependencies; its pinned executable and local lexicon data work. First implement a small local adapter that builds each request from only the acting public view, samples the hidden rack only from the view's unseen multiset, parses/applies emitted actions, and charges end-to-end per-turn wall time. Then preflight a genuinely reachable pass position, ordinary and late actions, time-limit provenance, and complete bilateral clock accounting. If adapter work proves infeasible, move to pinned Quackle as directed. No strength claim or champion change.
