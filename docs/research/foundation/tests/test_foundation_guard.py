#!/usr/bin/env python3
"""Fixtures and mutation probes for foundation contracts/guard/checks."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOUNDATION = HERE.parent
import sys
sys.path.insert(0, str(FOUNDATION))

import contracts as C  # noqa: E402
import foundation_checks as FC  # noqa: E402
import foundation_guard as G  # noqa: E402


def tmp_root() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-foundation-test-"))
    (root / "mitsake" / "scrabble_engine").mkdir(parents=True)
    (root / "mitsake" / "scripts").mkdir(parents=True)
    (root / "mitsake" / "lexicons").mkdir(parents=True)
    (root / "mitsake" / "lexicons" / "nwl23.txt").write_text("CAT\nAT\n", encoding="utf-8")
    (root / "mitsake" / "pyproject.toml").write_text("[project]\nname='fixture'\n", encoding="utf-8")
    (root / "mitsake" / "scrabble_engine" / "agents.py").write_text(
        "class SearchAgent:\n"
        "    def __init__(self, candidates: int = 6, trials: int = 4, rollout_depth: int = 1,\n"
        "                 rollout_utility: str = 'legacy', reply_eval: str = 'max_score',\n"
        "                 candidate_pool: str = 'equity', reject_score_sacrifice_override: bool = True,\n"
        "                 pair_trial_samples: bool = False, isolated_trial_sampling: bool = False,\n"
        "                 exact_endgame: bool = True, exact_endgame_tile_threshold: int = 6,\n"
        "                 rollout_depth_ms_cap: float = 2500.0, total_decision_deadline_ms=None,\n"
        "                 search_decision_deadline_reserve_ms: float = 0.0):\n"
        "        pass\n", encoding="utf-8")
    (root / "mitsake" / "scripts" / "ex043_macondo_panel.py").write_text(
        "import argparse\nparser=argparse.ArgumentParser()\n"
        "parser.add_argument('--search-candidates', type=int, default=None)\n"
        "parser.add_argument('--games', type=int, default=10)\n", encoding="utf-8")
    return root


def write_identity(root: Path) -> dict:
    man = G.build_identity_manifest(root)
    G.write_json(root / "docs" / "research" / "foundation" / G.IDENTITY_NAME, man)
    return man


def make_register(root: Path, item_status="IN_PROGRESS", restrictions=None, blockers=None):
    items = [
        {"id": "FOUND-INFO-01", "title": "fixture invariants", "requirement": "public state canonical",
         "source_evidence": "fixture", "affected_subsystem": "game.py; agents.py",
         "production_reachability": "production", "severity": "critical", "owner": "development",
         "dependencies": [], "status": item_status, "acceptance_criteria": "tests pass",
         "verification_procedure": "fixture check", "implementation_evidence": ["fixture impl"],
         "independent_verification_evidence": ["docs/research/foundation/verification/info_set_canonical.json"] if item_status == "RESOLVED_VERIFIED" else [],
         "remaining_uncertainty": "fixture", "regression_protection": "fixture test",
         "closure_or_deferral_justification": None},
        {"id": "FOUND-SUBSYSTEMS-10", "title": "coverage", "requirement": "coverage",
         "source_evidence": "fixture", "affected_subsystem": "all", "production_reachability": "all",
         "severity": "medium", "owner": "development", "dependencies": [], "status": "IN_PROGRESS",
         "acceptance_criteria": "coverage", "verification_procedure": "gate",
         "implementation_evidence": ["fixture"], "independent_verification_evidence": [],
         "remaining_uncertainty": "fixture", "regression_protection": "fixture",
         "closure_or_deferral_justification": None},
    ]
    subs = []
    for i in range(22):
        subs.append({"id": f"sub_{i}", "name": f"Subsystem {i}", "critical_invariants": "fixture invariants",
                     "principal_dependencies": "fixture", "verification_coverage": "fixture",
                     "unresolved_risks": "fixture", "production_relevance": "fixture"})
    status_vocab = sorted({
        "PENDING", "INVESTIGATING", "CONFIRMED", "IN_PROGRESS", "AWAITING_VERIFICATION",
        "RESOLVED_VERIFIED", "ALREADY_SATISFIED_VERIFIED", "NOT_APPLICABLE_VERIFIED",
        "DEFERRED_WITH_JUSTIFICATION", "BLOCKED", "REGRESSION_DETECTED"})
    reg = {"schema": "mitsake-foundational-remediation-register/v1", "created": "2026-12-26",
           "authority": "fixture", "status_vocabulary": status_vocab,
           "production_release_blockers": blockers if blockers is not None else ["FOUND-INFO-01"],
           "active_experiment_restrictions": restrictions or [],
           "reconciliation": {"completion_claimed": False}, "items": items, "subsystems": subs}
    G.write_json(root / "docs" / "research" / "foundation" / G.REGISTER_NAME, reg)
    return reg


class ContractTests(unittest.TestCase):
    def test_incompatible_quantities_fail_closed(self):
        pairs = [
            ("raw_action_score", "terminal_score_settlement"),
            ("score_spread", "match_point_expectation"),
            ("retained_rack_value", "replenished_rack_value"),
            ("exact_value", "lower_bound"),
            ("completed_search", "interrupted_result"),
            ("genuine_zero", "missing_asset"),
            ("public_information", "privileged_diagnostic"),
            ("requested_budget_ms", "actual_charged_ms"),
            ("development_proxy", "competitive_strength_evidence"),
        ]
        for a, b in pairs:
            self.assertFalse(C.check_quantity_compat(a, b)["ok"], f"{a} vs {b}")
            self.assertFalse(C.check_quantity_compat(b, a)["ok"], f"{b} vs {a}")
        self.assertTrue(C.check_quantity_compat("match_point_expectation", "match_point_expectation")["ok"])
        self.assertFalse(C.check_quantity_compat("raw_action_score", "unknown_qty")["ok"])

    def test_quantity_value_and_evidence_levels(self):
        self.assertTrue(C.check_quantity_value({"quantity": "raw_action_score", "value": 10, "unit": "points"})["ok"])
        r = C.check_quantity_value({"quantity": "missing_asset", "value": 0, "missing": True})
        self.assertFalse(r["ok"])
        bad = {"level": "proxy_improvement", "claim": "gain", "scope": "cohort", "source": "x",
               "limitations": ["proxy only"], "claim_use": "competitive_strength_claim"}
        self.assertFalse(C.validate_evidence_record(bad)["ok"])
        good = {"level": "independently_replicated_competitive_improvement", "claim": "gain", "scope": "fresh cohort",
                "source": "panel", "limitations": ["one opponent"], "claim_use": "champion_adoption"}
        self.assertTrue(C.validate_evidence_record(good)["ok"])
        fail_refute = {"level": "development_diagnostic", "claim": "failed", "scope": "cohort", "source": "x",
                       "limitations": ["small"], "outcome": "failed", "claim_use": "universal_mechanism_refutation"}
        self.assertFalse(C.validate_evidence_record(fail_refute)["ok"])

    def test_provenance_contamination_fails_closed(self):
        good = {
            "source_revision": "abc123",
            "identity": "current_worktree_experimental_baseline",
            "artifacts": {"docs/result.json": "a" * 64},
            "data_splits": {"exploratory": ["p1"], "validation": ["p2"], "heldout": ["p3"]},
            "contamination": {"outcome_conditioned": False,
                              "heldout_touched_during_development": False,
                              "hidden_information_used_in_decision": False},
        }
        self.assertTrue(C.validate_provenance_contamination(good, rank=8)["ok"])
        overlap = json.loads(json.dumps(good))
        overlap["data_splits"]["validation"].append("p1")
        self.assertFalse(C.validate_provenance_contamination(overlap, rank=8)["ok"])
        cont = json.loads(json.dumps(good))
        cont["contamination"]["heldout_touched_during_development"] = True
        self.assertFalse(C.validate_provenance_contamination(cont, rank=8)["ok"])
        cond = json.loads(json.dumps(good))
        cond["contamination"]["outcome_conditioned"] = True
        self.assertFalse(C.validate_provenance_contamination(cond, rank=8, claim_use="competitive_strength_claim")["ok"])
        self.assertTrue(C.validate_provenance_contamination(cond, rank=5)["ok"])
        hidden = json.loads(json.dumps(good))
        hidden["contamination"]["hidden_information_used_in_decision"] = True
        self.assertFalse(C.validate_provenance_contamination(hidden, rank=8)["ok"])
        badpath = json.loads(json.dumps(good))
        badpath["artifacts"] = {"../outside.json": "a" * 64}
        self.assertFalse(C.validate_provenance_contamination(badpath, rank=8)["ok"])
        baddigest = json.loads(json.dumps(good))
        baddigest["artifacts"] = {"docs/result.json": "not-a-sha"}
        self.assertFalse(C.validate_provenance_contamination(baddigest, rank=8)["ok"])
        self.assertFalse(C.validate_provenance_contamination({}, rank=8)["ok"])


class CheckValidatorMutationTests(unittest.TestCase):
    def test_tile_conservation_detects_swapped_tile(self):
        def tile_state():
            board = [[None] * 15 for _ in range(15)]
            bag = []
            for letter, count in FC.REFERENCE_DISTRIBUTION.items():
                bag.extend([letter] * count)
            racks = [bag[-7:], bag[-14:-7]]
            bag = bag[:-14]
            for idx, ch in enumerate("CAT"):
                bag.remove(ch)
                board[7][6 + idx] = ch
            return {"board": board, "racks": racks, "bag": bag}
        st = tile_state()
        self.assertTrue(FC.validate_tile_state(st)["ok"])
        bad = json.loads(json.dumps(st))
        # replace one tile token with a different letter (total 100, wrong per-letter counts)
        idx = 0
        old = bad["bag"][idx]
        bad["bag"][idx] = next(ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if ch != old)
        self.assertFalse(FC.validate_tile_state(bad)["ok"])

    def test_atomic_and_info_set_validators(self):
        self.assertTrue(FC.validate_atomic_rollback({"x": 1}, {"x": 1}, True)["ok"])
        self.assertFalse(FC.validate_atomic_rollback({"x": 1}, {"x": 2}, True)["ok"])
        self.assertFalse(FC.validate_atomic_rollback({"x": 1}, {"x": 1}, False)["ok"])
        self.assertTrue(FC.validate_info_set_views(["{}", "{}"], [["A", "B"]])["ok"])
        self.assertFalse(FC.validate_info_set_views(["{}", "{\"x\":1}"], [["A", "B"]])["ok"])
        self.assertFalse(FC.validate_info_set_views(["{}", "{}"], [["B", "A"]])["ok"])

    def test_movegen_and_blank_scoring_mutants(self):
        exp = [{"placements": [[7, 7, "A", False]], "score": 2}]
        self.assertTrue(FC.validate_movegen_fixture(exp, exp)["ok"])
        self.assertFalse(FC.validate_movegen_fixture([], exp)["ok"])
        self.assertFalse(FC.validate_movegen_fixture(exp + [{"placements": [[0, 0, "A", False]], "score": 2}], exp)["ok"])
        self.assertFalse(FC.validate_movegen_fixture([{**exp[0], "score": 3}], exp)["ok"])
        self.assertTrue(FC.validate_blank_score(8, 8)["ok"])
        self.assertFalse(FC.validate_blank_score(9, 8)["ok"])

    def test_exact_proof_clock_isolation_key_and_provenance_mutants(self):
        good = {"exact": True, "completed": True, "interrupted": False, "skipped_failed_actions": 0}
        self.assertTrue(FC.validate_exact_result_semantics(good)["ok"])
        self.assertFalse(FC.validate_exact_result_semantics({**good, "timed_out": True})["ok"])
        self.assertFalse(FC.validate_exact_result_semantics({**good, "skipped_failed_actions": 1})["ok"])
        self.assertFalse(FC.validate_exact_result_semantics({**good, "exact": True, "bound": "lower"})["ok"])
        self.assertTrue(FC.validate_exact_result_semantics({**good, "exact": False, "bound": "lower"})["ok"])
        self.assertTrue(FC.validate_key_sufficiency([{"a": 1}, {"a": 2}, {"a": 1}], ["k1", "k2", "k1"], [0, 1, 0])["ok"])
        self.assertFalse(FC.validate_key_sufficiency([{"a": 1}, {"a": 2}], ["k1", "k1"], [0, 1])["ok"])
        meas = [{"internal_ms": 100, "external_ms": 120, "charged_ms": 120, "requested_ms": 2000}]
        self.assertTrue(FC.validate_clock_contract(meas, 2000, 2100, 20)["ok"])
        self.assertFalse(FC.validate_clock_contract([{**meas[0], "charged_ms": 2200}], 2000, 2100, 20)["ok"])
        self.assertFalse(FC.validate_clock_contract([{**meas[0], "external_ms": 90}], 2000, 2100, 20)["ok"])
        self.assertTrue(FC.validate_config_isolation({"isolated": ["a", "b"], "interleaved": ["a", "b"]})["ok"])
        self.assertFalse(FC.validate_config_isolation({"isolated": ["a", "b"], "interleaved": ["a", "c"]})["ok"])
        c = {"quantity": "match_point_expectation", "value": 0.5, "unit": "match_points_in_0_0_5_1",
             "perspective": "candidate_or_search"}
        self.assertTrue(FC.validate_evaluation_perspective(c)["ok"])
        self.assertFalse(FC.validate_evaluation_perspective({**c, "unit": "points_difference"})["ok"])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.txt"; p.write_text("hi", encoding="utf-8")
            h = G.sha_file(p)
            self.assertTrue(FC.validate_artifact_hashes(Path(td), {"a.txt": h})["ok"])
            self.assertFalse(FC.validate_artifact_hashes(Path(td), {"a.txt": "bad"})["ok"])


class FoundationGuardFixtureTests(unittest.TestCase):
    def test_identity_snapshot_check_and_drift(self):
        root = tmp_root()
        man = write_identity(root)
        self.assertIn("current_worktree_production", man["identities"])
        self.assertEqual(man["identities"]["m1425_external_match_comparator"]["resolved_config"]["reject_score_sacrifice_override"], False)
        ok = G.identity_check(root)
        self.assertTrue(ok["ok"], ok)
        (root / "mitsake" / "scrabble_engine" / "agents.py").write_text(
            (root / "mitsake" / "scrabble_engine" / "agents.py").read_text(encoding="utf-8") + "\n# drift\n", encoding="utf-8")
        drifted = G.identity_check(root)
        self.assertFalse(drifted["ok"])
        self.assertIn("source", drifted["changed_components"])

    def test_admission_cache_reuse_invalidation_clock_seed_restrictions(self):
        root = tmp_root(); write_identity(root)
        (root / "docs" / "plan").mkdir(parents=True)
        (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
            "| seed | n | end | status | description |\n| --- | --- | --- | --- | --- |\n"
            "| 900001 | 20 | 900020 | RESERVED_NOT_INVOKED | M9002 main: fixture |\n", encoding="utf-8")
        make_register(root)
        snap = G.build_current_snapshot(root)
        vdir = root / "docs" / "research" / "foundation" / "verification"; vdir.mkdir(parents=True)
        rec = {"schema": G.SCHEMA_VERIFICATION, "check_id": "tile_conservation", "status": "pass",
               "depends_on": ["source", "config"],
               "dependency_hashes": {d: snap["component_hashes"][d] for d in ("source", "config")},
               "item_ids": ["FOUND-INV-03"], "method": "fixture"}
        G.write_json(vdir / "tile_conservation.json", rec)
        manifest = {
            "experiment_id": "M9002", "evidence_level": "development_diagnostic",
            "identity": "current_worktree_experimental_baseline",
            "comparator_identity": "current_worktree_experimental_baseline",
            "required_checks": ["tile_conservation"],
            "required_assets": ["nwl23.txt"],
            "seed_block": {"start": 900001, "end": 900020},
            "clock_contract": {"requested_decision_ms": 2000, "audit_ceiling_ms": 2100,
                               "internal_reserve_ms": 20, "boundary": "external_decision_wall_ms"},
            "output_schema": {"name": "fixture", "required_fields": ["advance_screen"]},
            "resource_requirements": {"max_cpu_minutes": 5},
        }
        mf = root / "manifest.json"; G.write_json(mf, manifest)
        r = G.admission_check(root, mf)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["checks"][-2]["name"] if False else next(c for c in r["checks"] if c["name"] == "verification_cache")["details"]["results"][0]["status"], "verified_cached")
        # cache reuse: second call same result
        self.assertTrue(G.admission_check(root, mf)["ok"])
        # dependency invalidation: changing engine source invalidates record depending on source
        agents = root / "mitsake" / "scrabble_engine" / "agents.py"
        agents.write_text(agents.read_text(encoding="utf-8") + "\n# dependency changed\n", encoding="utf-8")
        # identity drift blocks until identity refreshed; then cached record stale
        write_identity(root)
        r2 = G.admission_check(root, mf)
        self.assertFalse(r2["ok"])
        self.assertTrue(any("verification check stale" in e for e in r2["errors"]))
        # refresh the verification record for the new source -> passes again (cache reuse)
        snap2 = G.build_current_snapshot(root)
        rec2 = {**rec, "dependency_hashes": {d: snap2["component_hashes"][d] for d in ("source", "config")}}
        G.write_json(vdir / "tile_conservation.json", rec2)
        self.assertTrue(G.admission_check(root, mf)["ok"])
        # seed already consumed rejected
        (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
            "| seed | n | end | status | description |\n| --- | --- | --- | --- | --- |\n"
            "| 900001 | 20 | 900020 | CONSUMED | M9002 main: fixture |\n", encoding="utf-8")
        r3 = G.admission_check(root, mf)
        self.assertFalse(r3["ok"])
        self.assertTrue(any("seed" in e for e in r3["errors"]))
        # restriction by experiment id
        (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
            "| seed | n | end | status | description |\n| --- | --- | --- | --- | --- |\n"
            "| 900001 | 20 | 900020 | RESERVED_NOT_INVOKED | M9002 main: fixture |\n", encoding="utf-8")
        make_register(root, restrictions=[{"restriction": "hold", "affected_experiments": ["M9002"],
                                           "why": "fixture", "removal_condition": "none"}])
        r4 = G.admission_check(root, mf)
        self.assertFalse(r4["ok"])
        self.assertTrue(any("active research restriction" in e for e in r4["errors"]))

    def test_comparator_deviation_must_be_declared(self):
        root = tmp_root(); write_identity(root); make_register(root, blockers=[])
        manifest = {
            "experiment_id": "M9003", "evidence_level": "development_diagnostic",
            "identity": "current_worktree_experimental_baseline",
            "comparator_identity": "m1425_external_match_comparator",
            "required_checks": [], "required_assets": [],
            "clock_contract": {"requested_decision_ms": 2000, "audit_ceiling_ms": 2100,
                               "internal_reserve_ms": 20, "boundary": "x"},
        }
        mf = root / "m.json"; G.write_json(mf, manifest)
        r = G.admission_check(root, mf)
        self.assertFalse(r["ok"])
        self.assertTrue(any("undeclared comparator config deviations" in e for e in r["errors"]))
        manifest["declared_config_differences"] = [
            "reject_score_sacrifice_override", "search_decision_deadline_reserve_ms", "total_decision_deadline_ms"]
        G.write_json(mf, manifest)
        r2 = G.admission_check(root, mf)
        self.assertTrue(r2["ok"], r2)

    def test_stage_aware_admission_allows_exploration_but_blocks_bypass(self):
        root = tmp_root(); write_identity(root); make_register(root, blockers=[], restrictions=[])
        # Lightweight exploration admission does not require comparator/clock/production identity.
        manifest = {"experiment_id": "EXPL-001", "research_stage": "exploration",
                    "evidence_level": "mechanism_demonstration", "claim_use": "diagnostic",
                    "claim": "exploratory mechanism probe", "limitations": ["diagnostic only"]}
        mf = root / "expl.json"; G.write_json(mf, manifest)
        r = G.admission_check(root, mf)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["admission_mode"], "lightweight_exploration_or_development")
        self.assertTrue(any("diagnostic-only" in w for w in r["warnings"]))
        # Same lightweight label cannot admit production/external evidence.
        bypass = dict(manifest, evidence_level="production_integration_evidence")
        mf2 = root / "bypass.json"; G.write_json(mf2, bypass)
        rb = G.admission_check(root, mf2)
        self.assertFalse(rb["ok"])
        self.assertTrue(any("stage misclassification/bypass" in e for e in rb["errors"]))
        # Active restrictions still apply even in exploration.
        make_register(root, blockers=[], restrictions=[{"restriction": "hold", "affected_experiments": ["EXPL-001"],
                                                        "why": "fixture", "removal_condition": "none"}])
        rr = G.admission_check(root, mf)
        self.assertFalse(rr["ok"])
        self.assertTrue(any("active research restriction" in e for e in rr["errors"]))
        # Confirmation/default strict path still requires comparator identity.
        make_register(root, blockers=[], restrictions=[])
        strict = {"experiment_id": "M9004", "evidence_level": "development_diagnostic",
                  "clock_contract": {"requested_decision_ms": 2000, "audit_ceiling_ms": 2100,
                                     "internal_reserve_ms": 20, "boundary": "x"}}
        mf3 = root / "strict.json"; G.write_json(mf3, strict)
        rs = G.admission_check(root, mf3)
        self.assertFalse(rs["ok"])
        self.assertTrue(any("comparator_identity" in e for e in rs["errors"]))

    def test_provenance_falsification_regression_and_capability_index(self):
        root = tmp_root(); write_identity(root); make_register(root, blockers=[])
        (root / "docs" / "plan").mkdir(parents=True, exist_ok=True)
        (root / "docs" / "plan" / "benchmark-seeds.md").write_text(
            "| seed | n | end | status | description |\n| --- | --- | --- | --- | --- |\n"
            "| 900101 | 5 | 900105 | RESERVED_NOT_INVOKED | M9004 main: fixture |\n", encoding="utf-8")
        artifact = root / "out.json"; artifact.write_text("{}", encoding="utf-8")
        sha = G.sha_file(artifact)
        manifest = {
            "experiment_id": "M9004",
            "evidence_level": "production_integration_evidence",
            "identity": "current_worktree_experimental_baseline",
            "comparator_identity": "current_worktree_experimental_baseline",
            "required_checks": [], "required_assets": [],
            "clock_contract": {"requested_decision_ms": 2000, "audit_ceiling_ms": 2100,
                               "internal_reserve_ms": 20, "boundary": "external_decision_wall_ms"},
            "seed_block": {"start": 900101, "end": 900105},
            "dataset_split": {"exploratory": "dev-set", "validation": "val-set", "heldout": "held-set"},
            "output_schema": {"name": "fixture", "required_fields": ["result"]},
            "provenance": {
                "source_revision": "abc123",
                "identity": "current_worktree_experimental_baseline",
                "artifacts": {"out.json": sha},
                "data_splits": {"exploratory": ["p1"], "validation": ["p2"], "heldout": ["p3"]},
                "contamination": {"outcome_conditioned": False,
                                  "heldout_touched_during_development": False,
                                  "hidden_information_used_in_decision": False},
            },
            "falsification_plan": {"metric": "delta_mp", "threshold": 0.02,
                                   "decision_rule": "stop if 95% CI includes 0 or integrity failure"},
        }
        mf = root / "rank8.json"; G.write_json(mf, manifest)
        r = G.admission_check(root, mf)
        self.assertTrue(r["ok"], r)
        self.assertTrue(next(c for c in r["checks"] if c["name"] == "provenance_contamination")["ok"])
        self.assertTrue(next(c for c in r["checks"] if c["name"] == "falsification_plan")["ok"])
        # contaminated heldout / bad artifact hash / missing falsification fail closed
        bad = json.loads(json.dumps(manifest))
        bad["provenance"]["contamination"]["heldout_touched_during_development"] = True
        G.write_json(mf, bad)
        r2 = G.admission_check(root, mf)
        self.assertFalse(r2["ok"])
        self.assertTrue(any("contaminated heldout" in e for e in r2["errors"]))
        bad = json.loads(json.dumps(manifest))
        bad["provenance"]["artifacts"]["out.json"] = "0" * 64
        G.write_json(mf, bad)
        r3 = G.admission_check(root, mf)
        self.assertFalse(r3["ok"])
        self.assertTrue(any("artifact hash mismatch" in e for e in r3["errors"]))
        bad = json.loads(json.dumps(manifest)); bad.pop("falsification_plan")
        G.write_json(mf, bad)
        r4 = G.admission_check(root, mf)
        self.assertFalse(r4["ok"])
        self.assertTrue(any("falsification_plan required" in e for e in r4["errors"]))
        # regression detected blocks affirmative evidence
        G.write_json(mf, manifest)
        reg = json.loads((root / "docs" / "research" / "foundation" / G.REGISTER_NAME).read_text(encoding="utf-8"))
        reg["items"][0]["status"] = "REGRESSION_DETECTED"
        G.write_json(root / "docs" / "research" / "foundation" / G.REGISTER_NAME, reg)
        r5 = G.admission_check(root, mf)
        self.assertFalse(r5["ok"])
        self.assertTrue(any("REGRESSION_DETECTED" in e for e in r5["errors"]))
        # capability/dependency index is derived and layer/dependency closed
        make_register(root, blockers=["FOUND-INFO-01"])
        idx = G.build_capability_dependency_index(root)
        self.assertEqual(idx["schema"], G.SCHEMA_CAPABILITY_INDEX)
        self.assertEqual([l["layer"] for l in idx["layers"]], list(range(7)))
        reused = {x["id"] for x in idx["reused_capabilities"]}
        self.assertIn("remediation_register", reused)
        self.assertIn("observability_dashboard", reused)
        deps = {x["id"]: x for x in idx["remediation_dependencies"]}
        self.assertTrue(deps["FOUND-INFO-01"]["release_blocker"])
        self.assertEqual(deps["FOUND-INFO-01"]["depends_on"], [])

    def test_health_status_lifecycle_and_scan(self):
        root = tmp_root(); write_identity(root); make_register(root)
        # add duplicate panel tools and stale champion doc
        (root / "mitsake" / "scripts" / "m9001_panel_tools.py").write_text("M9001 x=1 id=20300001\n", encoding="utf-8")
        (root / "mitsake" / "scripts" / "m9002_panel_tools.py").write_text("M9002 x=1 id=20300002\n", encoding="utf-8")
        (root / "ai-vault-scrabble" / "AI_Vault").mkdir(parents=True)
        (root / "ai-vault-scrabble" / "AI_Vault" / "CHAMPION_REGISTRY.md").write_text("Updated: 2026-10-16\n", encoding="utf-8")
        h = G.compute_health(root)
        self.assertTrue(h["register_validation"]["ok"], h["register_validation"])
        item = next(x for x in h["items"] if x["id"] == "FOUND-INFO-01")
        self.assertEqual(item["foundation_status"], "unknown")
        scan = G.scan_complexity(root)
        ids = {f["id"] for f in scan["findings"]}
        self.assertIn("duplicate_panel_tools", ids)
        self.assertIn("champion_registry_dated", ids)
        # close item with independent evidence + fresh check -> verified
        snap = G.build_current_snapshot(root)
        vdir = root / "docs" / "research" / "foundation" / "verification"; vdir.mkdir(parents=True, exist_ok=True)
        G.write_json(vdir / "info_set_canonical.json", {
            "schema": G.SCHEMA_VERIFICATION, "check_id": "info_set_canonical", "status": "pass",
            "depends_on": ["source"], "dependency_hashes": {"source": snap["component_hashes"]["source"]},
            "item_ids": ["FOUND-INFO-01"], "method": "fixture"})
        reg = json.loads((root / "docs" / "research" / "foundation" / G.REGISTER_NAME).read_text(encoding="utf-8"))
        reg["items"][0]["status"] = "RESOLVED_VERIFIED"
        reg["items"][0]["independent_verification_evidence"] = ["verification/info_set_canonical.json"]
        G.write_json(root / "docs" / "research" / "foundation" / G.REGISTER_NAME, reg)
        h2 = G.compute_health(root)
        item2 = next(x for x in h2["items"] if x["id"] == "FOUND-INFO-01")
        self.assertEqual(item2["foundation_status"], "verified")
        # fail check -> failed
        G.write_json(vdir / "info_set_canonical.json", {
            "schema": G.SCHEMA_VERIFICATION, "check_id": "info_set_canonical", "status": "fail",
            "depends_on": ["source"], "dependency_hashes": {"source": snap["component_hashes"]["source"]},
            "item_ids": ["FOUND-INFO-01"], "method": "fixture"})
        h3 = G.compute_health(root)
        self.assertEqual(next(x for x in h3["items"] if x["id"] == "FOUND-INFO-01")["foundation_status"], "failed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
