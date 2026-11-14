"""Mechanical source audit for M507's sampled-future-rack response path."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs"
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-507_source_audit.json"


def function_body(source: str, marker: str) -> tuple[str, int]:
    start = source.index(marker)
    opening = source.index("{", start)
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index], opening + 1
    raise AssertionError(f"unterminated function: {marker}")


def line_number(source: str, offset: int) -> int:
    return source.count("\n", 0, offset) + 1


def main() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    trial, trial_start = function_body(source, "fn depth2_trial_value(")
    reply, reply_start = function_body(source, "pub fn counter_search_reply(")
    expected, expected_start = function_body(source, "fn counter_search_reply_expected(")
    expected_worlds, expected_worlds_start = function_body(
        source, "fn counter_search_reply_expected_on_worlds("
    )
    fixed_world_diag, _ = function_body(
        source, "pub fn diagnostic_counter_search_reply_expected("
    )
    mode_offset = source.index('"counter_search_expected" => 2,')
    assert '"counter_search" => 1,' in source
    assert '"counter_search_expected" => 2,' in source
    refill_offset = trial.index("if counter_search_mode == 1 {")
    draw_offset = trial.index("draw_tiles(py, bag_scratch, need, rng)?", refill_offset)
    response_offset = trial.index("counter_search_reply(", draw_offset)
    loop_offset = trial.index("while ply < effective_depth", draw_offset)
    assert refill_offset < draw_offset < loop_offset < response_offset
    call_end = trial.index(");", response_offset)
    call = trial[response_offset:call_end]
    assert "&opp_counts" in call and "&our_counts" in call
    assert "for (_, reply) in replies" in reply
    assert "counter.as_ref().map_or(0, |mv| mv.score) - reply.score" in reply
    assert "if value < lowest" in reply
    assert "cached_counter = counter" in trial
    assert "const REFILL_WORLDS: usize = 8;" in expected
    own_draw = expected_worlds.index("draw_tiles_from_world(&mut world_bag, order, &mut cursor, own_need)")
    assert "opponent_need" not in expected_worlds
    assert own_draw < expected_worlds.index("for (_, reply) in replies")
    assert "expected_counter_score / worlds.len() as f64 - reply.score as f64" in expected_worlds
    assert "counter_search_reply_expected_on_worlds(" in expected
    assert "select_expected_reply_index(&values)" in expected
    assert "counter_search_reply_expected_on_worlds(" in fixed_world_diag
    assert "counter_search_mode == 2 && ply == 0" in trial
    expected_call_offset = trial.index("counter_search_reply_expected(")
    root_refill_offset = trial.index("// The root refills immediately after its preceding play", expected_call_offset)
    reply_apply_offset = trial.index("board = apply_placements(&board, &mv.placements)", root_refill_offset)
    assert expected_call_offset < root_refill_offset < reply_apply_offset
    assert "counter_search_mode == 1 && ply == 1" in trial
    result = {
        "experiment_id": "M-507",
        "status": "SAMPLED_FUTURE_REFILL_VISIBILITY_CONFIRMED",
        "source": "mitsake/scrabble_native/src/search.rs",
        "expected_mode_dispatch_line": line_number(source, mode_offset),
        "future_refill_sample_line": line_number(source, trial_start + draw_offset),
        "response_selection_call_line": line_number(source, trial_start + response_offset),
        "reply_selector_line": line_number(source, reply_start),
        "expected_reply_selector_line": line_number(source, expected_worlds_start),
        "findings": [
            "Legacy EX-224 counter_search draws our hypothetical refill before selecting the reply and passes that rack into the opponent reply minimizer.",
            "The separate counter_search_expected mode does not pre-draw our refill before the reply.",
            "Its selector samples exactly eight residual-bag orders, draws the root's post-play refill first in every shared world, and selects one reply by expected counter-score minus reply-score.",
            "After the reply is selected without seeing that refill, the actual trial draws the root refill before applying the opponent move; cached clairvoyant counter reuse remains restricted to legacy mode.",
            "A deterministic native fixed-world diagnostic calls the same per-reply evaluator and selection helper used by the production mode.",
            "Default score-mode depth2 enters neither special counter-search branch.",
        ],
        "limitations": "Mechanical source-order audit; does not measure competitive impact or prove that the approximate eight-world belief matches opponent beliefs in live play.",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
