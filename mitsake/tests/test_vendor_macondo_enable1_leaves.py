"""Vendor script smoke."""

from pathlib import Path

from scripts.vendor_macondo_enable1_leaves import install_leaves


def test_install_leaves_dry_run_returns_three_targets(tmp_path: Path):
    paths = install_leaves(tmp_path, dry_run=True)
    assert len(paths) == 3
    assert paths[0].name == "ENABLE1.klv2"
