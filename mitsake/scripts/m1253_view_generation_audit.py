"""Outcome-excluding integrity audit for M1253's current-default baseline."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import m1247_view_generation_audit as audit

audit.EXPERIMENT_ID = "M1253"
audit.BASE_SEED = 20302707
audit.CLUSTERS = 40
audit.GAMES = 80
audit.EXPECTED_WORKERS = 4
audit.EXPECTED_SIU_MODEL = "macondo-tf"


if __name__ == "__main__":
    raise SystemExit(audit.main())
