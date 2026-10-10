# Stack decision

ID: D-001. Date: 2026-10-10. Status: active.

## What was installed

| Candidate | Check | Result |
| --- | --- | --- |
| Python | `python --version` | 3.13.14, `pytest` 9.1.1, `pip` 26.1.2 |
| Rust | `rustc`, `cargo` | not on PATH |
| C++ | `g++`, `gcc`, `clang`, `cmake` | not on PATH |
| Go | `go version` | not on PATH |
| Git | `git --version` | 2.47.1.windows.1 |
| GPU | `Win32_VideoController` | AMD Radeon 780M only. No NVIDIA GPU. |

CPU: AMD Ryzen 7 PRO 8840HS, 8 cores / 16 threads. RAM: 27.7 GB, about 8.2 GB free at inspection. Disk C: about 199 GB free.

## Choice

Python 3.13, standard library only, for the rules engine, agents, tests, and match runner. `pytest==9.1.1` is the only pinned development dependency.

## Why

The first milestone is a correct rules core and a measured baseline. Python is the only language in the shortlist that can build that today. Move generation on ENABLE is about 40 ms per position, which is enough for one-ply agents (a full game was 2.4 s). It is not enough for a large Monte Carlo match: the search probe produced about 10 opponent replies per second.

A mixed Python-plus-compiled stack is not justified yet. There is no trained model to host, and no profile that isolates the hot function.

## Rejected for this milestone

- Rust: best long-term fit for a safe fast generator, but the toolchain is absent and the rules are not yet the thing a port would speed up in a measured way.
- C++: Quackle's language. Same toolchain gap, and copying that project would violate the from-scratch requirement.
- Go: Macondo's language. Same toolchain gap.
- A neural net in this run: no evidence yet that the handcrafted leave is even better than score. HY-001 was inconclusive.

## Revisit when

A profile shows the move generator cannot reach about 50 opponent replies per second after a straightforward Python improvement, and a compiler can be installed without a large unrelated setup. Record that as a new decision. Do not delete D-001.
