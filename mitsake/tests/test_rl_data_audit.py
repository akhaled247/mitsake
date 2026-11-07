import json

import pytest

from scripts.rl_data_audit import audit_jsonl, audit_rows


def test_audit_distinguishes_static_candidates_from_teacher_values():
    report = audit_rows([
        {
            "seed": 11,
            "game_index": 0,
            "chosen": {"notation": "8D WORRIT 26"},
            "top_candidates": [
                {"notation": "8D WORRIT 26", "equity": 25.7},
                {"notation": "H4 WORRIT 26", "equity": 25.7},
            ],
            "macondo_reply": {"notation": "7I UPGAZED 84"},
            "public_view": {"rack_len": 7},
        },
        {
            "seed": 12,
            "game_index": 1,
            "top_candidates": [{"notation": "A1 TEST 4", "teacher_rank": 1}],
        },
    ])
    assert report["rows"] == 2
    assert report["unique_seeds"] == 2
    assert report["unique_seed_game_groups"] == 2
    assert report["candidate_snapshot_rows"] == 2
    assert report["candidate_snapshot_items"] == 3
    assert report["rows_with_teacher_candidate_values"] == 1
    assert report["rows_with_observed_opponent_reply"] == 1
    assert report["forbidden_hidden_field_paths"] == []


def test_audit_rejects_hidden_rack_fields_even_when_nested():
    report = audit_rows([
        {"seed": 1, "game_index": 0, "private": {"opponent_rack": ["A", "E"]}}
    ])
    assert report["forbidden_hidden_field_paths"] == ["$.private.opponent_rack"]


def test_audit_jsonl_reports_malformed_line(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text('{"seed": 1, "game_index": 0}\nnot-json\n', encoding="utf-8")
    with pytest.raises(ValueError, match=r"rows.jsonl:2: invalid JSON"):
        audit_jsonl(path)
