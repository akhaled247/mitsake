# Session 164 — EX-271 crushed; route next survey

## Closed EX-271 / M-295

EX-271 applied a fixed exact-mean opponent-rack point control variate to the uniform four-worker, 64-trial court. It was screened on paired seeds `20265826-20265830` against pinned Macondo v0.13.8. Treatment spreads were `−97, −103, −68, +50, −14`: mean **−46.4**, 95% CI **−102.82 to +10.02**, score rate **0.20 (1–4)**. It is crushed under the preregistered `mean <= −40` rule.

Raw-value control spreads were `−67, +87, −68, +99, −14`: mean **+7.4**, 95% CI **−63.82 to +78.62**, score rate **0.40 (2–3)**. Paired treatment-minus-control was **−53.8** (95% paired t CI, df=4: **−151.81 to +44.21**). Treatment search compute was **2,580.6ms/decision**, 18.9% higher than control at **2,169.7ms**, failing the ±5% match gate. Treatment's rack-point estimator had raw per-candidate variance **677.043**, adjusted variance **698.894**, covariance **+2.415**, ratio **1.0323**. The correction increased rather than reduced measured variance.

The actual turn traces show Macondo bingos remained decisive: 83/57/79 point plays in treatment seed 20265826; 78/82 early and 72 later in seed 20265827; and 89/90/86 in seed 20265828. All ten games were replayed. Replay mean absolute spread divergence was **30.2** points for treatment and **70.2** for control, with one and two sign disagreements respectively.

Correctness and build evidence: release extension built successfully; focused Rust/Python tests passed (26 Python tests, plus Rust CV unit test); the Rust fixture exhaustively checked the centered adjustment over all 2-tile draws from a tiny bag and includes a synthetic variance-reduction case. Full post-change pytest: **505 passed, 1 skipped**. No pytest overlapped either panel.

See [EX-271 results](experiments/EX-271_rack_point_control_variate_results.md), preregistration, panel JSON, actual turn traces, and treatment/control replay JSONL. Screen seeds `20265826-20265830` are consumed. Retire conditional paired confirms `20265831-20265850` and guardrail `20265851-20265855` unused. Next fresh seed: `20265856`.

## Routing

M-295 is complete. M-296 is active to survey the next untried mechanism, register fresh seeds from `20265856`, and preregister one integrated exploration package before implementation. Rung 13 remains blocked; EX-182 remains the only formal promotion court. No champion change or commit.
