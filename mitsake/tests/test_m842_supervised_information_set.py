import copy
import hashlib
import json
from pathlib import Path

from scripts import m842_supervised_information_set as m842
from scripts.m842_supervised_information_set import (
    CHILD_CAP_SECONDS,
    SOURCE_SEEDS,
    preflight,
)

_M839_SCRIPT = "mitsake/scripts/m839_scrabble_second_decision.py"
_LEXICON = "mitsake/lexicons/nwl23.txt"
_KNOWN_MISMATCH_HASH = "0" * 64


def _frozen_source_sha256() -> dict[str, str]:
    frozen = json.loads(m842.M839_FREEZE.read_text(encoding="utf-8-sig"))
    return dict(frozen["source_sha256"])


def _live_source_hashes() -> dict[str, str]:
    return {
        relative: hashlib.sha256((m842.ROOT / relative).read_bytes()).hexdigest()
        for relative in _frozen_source_sha256()
    }


def _patch_expected_source_hashes(monkeypatch, expected: dict[str, str]) -> None:
    orig_loads = m842.json.loads

    def loads(payload, *args, **kwargs):
        data = orig_loads(payload, *args, **kwargs)
        if isinstance(data, dict) and "source_sha256" in data:
            data = copy.deepcopy(data)
            data["source_sha256"] = {
                relative: expected.get(relative, digest)
                for relative, digest in data["source_sha256"].items()
            }
        return data

    monkeypatch.setattr(m842.json, "loads", loads)
    monkeypatch.setattr(m842, "M839_SOURCE_HASH", expected[_M839_SCRIPT])
    monkeypatch.setattr(m842, "LEXICON_HASH", expected[_LEXICON])


def _install_game_seed_output_guards(monkeypatch):
    records = {"game_calls": [], "writes": [], "worker": 0, "parent": 0}

    def write_text(self, *args, **kwargs):
        records["writes"].append(str(self))
        raise AssertionError(f"preflight must not write {self}")

    def write_bytes(self, *args, **kwargs):
        records["writes"].append(str(self))
        raise AssertionError(f"preflight must not write {self}")

    monkeypatch.setattr(Path, "write_text", write_text)
    monkeypatch.setattr(Path, "write_bytes", write_bytes)

    def worker(*args, **kwargs):
        records["worker"] += 1
        raise AssertionError("preflight must not start the supervised worker")

    def parent(*args, **kwargs):
        records["parent"] += 1
        raise AssertionError("preflight must not start the supervised parent")

    monkeypatch.setattr(m842, "_worker", worker)
    monkeypatch.setattr(m842, "run_parent", parent)

    game = __import__("sys").modules.get("scrabble_engine.game")
    if game is not None and hasattr(game, "Game"):
        for name in ("new", "apply"):
            if hasattr(game.Game, name):
                def blocked(*args, _name=name, **kwargs):
                    records["game_calls"].append(_name)
                    raise AssertionError(f"preflight must not call Game.{_name}")

                monkeypatch.setattr(game.Game, name, blocked)
    return records


def _assert_no_game_seed_or_outputs(result, records) -> None:
    assert result["seed_frame_touched"] is False
    assert result["nwl23_loaded_for_game"] is False
    assert result["game_evaluations"] == 0
    assert records["game_calls"] == []
    assert records["writes"] == []
    assert records["worker"] == 0
    assert records["parent"] == 0


def test_m842_has_fresh_seed_frame_and_bounded_parent():
    assert SOURCE_SEEDS == tuple(range(8421001, 8421011))
    assert SOURCE_SEEDS[0] > 8391010
    assert CHILD_CAP_SECONDS == 120.0


def test_m842_source_free_preflight_does_not_touch_game_or_seed_frame(monkeypatch):
    _patch_expected_source_hashes(monkeypatch, _live_source_hashes())
    records = _install_game_seed_output_guards(monkeypatch)
    result = preflight()
    assert result["status"] == "PASS"
    _assert_no_game_seed_or_outputs(result, records)
    assert all(result["reference_sources"]["checks"].values())


def test_m842_preflight_fails_closed_on_mismatched_source_hash_without_game_or_seed_access(
    monkeypatch,
):
    expected = _frozen_source_sha256()
    expected["mitsake/scrabble_engine/evaluate.py"] = _KNOWN_MISMATCH_HASH
    _patch_expected_source_hashes(monkeypatch, expected)
    records = _install_game_seed_output_guards(monkeypatch)
    result = preflight()
    assert result["status"] == "FAIL"
    _assert_no_game_seed_or_outputs(result, records)
    assert result["reference_sources"]["pass"] is False
    assert result["reference_sources"]["checks"]["all_m839_frozen_sources_match"] is False
    assert not all(result["reference_sources"]["checks"].values())
