#!/usr/bin/env python3
"""Isolated tests for position_lab.py (hidden-info safety, splits, sync)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))

import position_lab as pl  # noqa: E402


def sample_pv(**extra):
    pv = {
        "board": [[None] * 15 for _ in range(15)],
        "rack": "AEIRST?",
        "scores": [10, 20],
        "bag_count": 0,
        "unseen": {"A": 1, "E": 1},
        "opponent_rack_size": 5,
        "player": 0,
        "consecutive_zeros": 0,
        "endgame_mode": "western",
        "public_history": ["8D AIR 10"],
    }
    pv.update(extra)
    return pv


def make_fixture() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-poslab-test-"))
    exp = root / "ai-vault-scrabble" / "AI_Vault" / "experiments"
    exp.mkdir(parents=True)
    # M-690 style rows
    (exp / "M-690_pilot_positions.json").write_text(json.dumps({
        "experiment": "M690", "split": "pilot",
        "hidden_rack_or_bag_order_serialized": False,
        "complete": True,
        "rows": [
            {"board": [[None] * 15 for _ in range(15)], "rack": "AEIRSTX", "scores": [1, 2],
             "bag_count": 86, "unseen": {"A": 1}, "opponent_rack_size": 7, "player": 0,
             "consecutive_zeros": 0, "public_history": [], "phase": "opening",
             "source_seed": 123, "turn_index": 3, "root_sha256": "a" * 64,
             "legal_play_count": 9},
            {"board": [[None] * 15 for _ in range(15)], "rack": "AEIRSTX", "scores": [2, 2],
             "bag_count": 0, "unseen": {}, "opponent_rack_size": 7, "player": 0,
             "consecutive_zeros": 0, "public_history": [], "phase": "low_bag",
             "source_seed": 124, "turn_index": 40, "root_sha256": "b" * 64},
        ]
    }), encoding="utf-8")
    # frozen positions (M-1056 style)
    (exp / "M-1056_frozen_positions.json").write_text(json.dumps({
        "experiment_id": "M-1056", "status": "POSITIONS_FROZEN_PRE_SOLVER",
        "hidden_state_excluded": True, "positions": [
            {"source": "x", "view_sha256": "c" * 64, "turn_index": 20, "seed": 55,
             "public_view": sample_pv(), "stratum": "lead"},
        ]
    }), encoding="utf-8")
    # M1100 style with split per row + recorded action metadata (must not be copied)
    (exp / "M1100_positions_frozen.json").write_text(json.dumps({
        "experiment_id": "M1100", "status": "positions",
        "positions": [
            {"position_id": "M1100-L01", "split": "development", "stratum": "loss",
             "public_view": sample_pv(bag_count=80, rack="AEIRSTX", public_history=[]),
             "recorded_action": "SECRET_ACTION", "roots": ["SECRET_ROOT"]},
            {"position_id": "M1100-H01", "split": "heldout", "stratum": "win",
             "public_view": sample_pv(bag_count=5, rack="AEIRSTX", public_history=[]),
             "recorded_action": "OTHER"},
        ]
    }), encoding="utf-8")
    return root


class PositionLabTests(unittest.TestCase):
    def setUp(self):
        self.root = make_fixture()
        self.lab = self.root / "lab"

    def test_sync_normalizes_splits_categories_and_omits_outcome_labels(self):
        man = pl.sync_lab(self.root, self.lab)
        self.assertEqual(man["record_count"], 5)
        self.assertEqual(man["splits"].get("exploratory"), 4)
        self.assertEqual(man["splits"].get("heldout"), 1)
        recs = pl.load_corpus(self.lab / "positions.jsonl")
        by_exp = {r["experiment_id"]: [] for r in recs}
        for r in recs:
            by_exp[r["experiment_id"]].append(r)
        self.assertEqual(len(by_exp["M690"]), 2)
        opening = next(r for r in by_exp["M690"] if r["phase"] == "opening")
        self.assertIn("opening", opening["categories"])
        self.assertEqual(opening["split"], "exploratory")
        self.assertEqual(opening["source_split"], "pilot")
        m1100_dev = next(r for r in by_exp["M1100"] if r["position_id"] == "M1100-L01")
        self.assertEqual(m1100_dev["split"], "exploratory")
        self.assertEqual(m1100_dev["source_split"], "development")
        self.assertIn("loss", m1100_dev["categories"])
        # Recorded outcome/root fields are never copied into the lab.
        blob = (self.lab / "positions.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("SECRET_ACTION", blob)
        self.assertNotIn("SECRET_ROOT", blob)
        self.assertNotIn("recorded_action", blob)
        self.assertTrue((self.lab / "manifest.json").is_file())
        v = pl.validate_corpus(recs)
        self.assertTrue(v["ok"], v["errors"])

    def test_sync_is_idempotent_and_detects_conflicts(self):
        pl.sync_lab(self.root, self.lab)
        size1 = (self.lab / "positions.jsonl").read_text(encoding="utf-8")
        man2 = pl.sync_lab(self.root, self.lab)
        self.assertEqual(man2["added"], 0)
        self.assertEqual(man2["already_present"], 5)
        self.assertEqual(size1, (self.lab / "positions.jsonl").read_text(encoding="utf-8"))

    def test_hidden_field_rejection_and_add(self):
        bad = {
            "position_id": "BAD-1", "split": "exploratory",
            "public_view": sample_pv(opponent_rack="AEIOU")
        }
        f = self.root / "bad.json"
        f.write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaises(ValueError):
            pl.add_positions(self.root, self.lab, f, default_split="exploratory", category=[])
        bad2 = {"public_view": sample_pv(extra_hidden="x")}
        self.assertTrue(any("non-allowlisted" in e for e in pl.validate_public_view(bad2["public_view"])))
        nested = sample_pv(public_history=[{"opponent_rack": "AAA"}])
        self.assertTrue(any("forbidden" in e for e in pl.validate_public_view(nested)))

        good = {
            "experiment_id": "M9999",
            "position_id": "M9999-1",
            "split": "validation",
            "categories": ["defensive"],
            "public_view": sample_pv(bag_count=35, rack="AEIRSTX", public_history=[]),
        }
        gf = self.root / "good.json"
        gf.write_text(json.dumps([good]), encoding="utf-8")
        man = pl.add_positions(self.root, self.lab, gf, default_split="exploratory", category=["manual"])
        self.assertEqual(man["record_count"], 1)
        rec = pl.load_corpus(self.lab / "positions.jsonl")[0]
        self.assertEqual(rec["split"], "validation")
        self.assertIn("defensive", rec["categories"])
        self.assertIn("manual", rec["categories"])
        self.assertEqual(rec["phase"], "midgame")

    def test_split_leakage_validation_flags_duplicate_public_view_across_splits(self):
        pv = sample_pv()
        r1, _ = pl.build_record(exp="M1", source_path="a", source_id="1", public_view=pv,
                                split_hint="exploratory", default_split="exploratory",
                                source_split=None, categories=["x"], provenance={"source_path": "a"})
        r2, _ = pl.build_record(exp="M2", source_path="b", source_id="2", public_view=pv,
                                split_hint="heldout", default_split="exploratory",
                                source_split=None, categories=["x"], provenance={"source_path": "b"})
        out = pl.validate_corpus([r1, r2])
        self.assertFalse(out["ok"])
        self.assertTrue(any("multiple splits" in e for e in out["errors"]))

    def test_cli_list_show_stats_and_validate(self):
        pl.sync_lab(self.root, self.lab)
        base = [sys.executable, str(TOOLS / "position_lab.py")]
        common = ["--root", str(self.root), "--lab-dir", str(self.lab)]
        r = subprocess.run(base + ["list", "--category", "endgame"] + common,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("M1056", r.stdout)
        r2 = subprocess.run(base + ["list", "--json", "--split", "heldout"] + common,
                            capture_output=True, text=True, timeout=30)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        rows = json.loads(r2.stdout)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["split"], "heldout")
        r3 = subprocess.run(base + ["show", rows[0]["position_id"]] + common,
                            capture_output=True, text=True, timeout=30)
        self.assertEqual(r3.returncode, 0, r3.stderr)
        shown = json.loads(r3.stdout)
        self.assertIn("public_view", shown)
        self.assertNotIn("recorded_action", shown)
        r4 = subprocess.run(base + ["validate", "--json"] + common,
                            capture_output=True, text=True, timeout=30)
        self.assertEqual(r4.returncode, 0, r4.stderr)
        self.assertTrue(json.loads(r4.stdout)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
