# Session log

## 2026-10-10

- Inspected the machine. Python 3.13.14 and git were present. Rust, Go, and C++ compilers were not. No NVIDIA GPU.
- Downloaded ENABLE. Did not download CSW24.
- Wrote the engine and tests. First `pytest` run: 31 passed, 2.55 s. After the one-game interval fix: 33 passed, 2.22 s.
- Timed ENABLE: load 1.027 s, opening 672 moves in 0.038 s, one game 2.42 s.
- Preregistered HY-001 (30 games) and HY-002 (20 games), then ran them. HY-001 inconclusive (16/1/13, score-rate 0.55). HY-002 greedy won 20/20, mean spread +403.
- Search probe on the seed-7 opening: 1.938 s, `H8 PIBAL 20`.
- Demo game seed 7, heuristic vs greedy: 444–325, heuristic went out. Not part of HY-001.
- Fixed one-game summaries so they emit null instead of NaN. Patched `sample_game.json` in place. Did not rerun the 30- or 20-game files.
