"""Vendor script for Macondo NWL23 kwg + klv2."""

from pathlib import Path

from scripts.vendor_macondo_nwl23_data import (
    LEXICON_FILE_URL_BASE,
    NWL23_FILES,
    install_nwl23_data,
    url_for,
)


def test_url_for_matches_macondo_download_base():
    assert url_for("NWL23", ".kwg").startswith(LEXICON_FILE_URL_BASE)
    assert url_for("NWL23", ".kwg").endswith("NWL23.kwg")


def test_nwl23_file_list():
    assert NWL23_FILES == ("NWL23.kwg", "NWL23.klv2")


def test_install_nwl23_data_dry_run_targets_gaddag_dir(tmp_path: Path):
    paths = install_nwl23_data(tmp_path, dry_run=True)
    assert len(paths) == 2
    assert paths[0].parent.name == "gaddag"
    assert paths[0].name == "NWL23.kwg"
    assert paths[1].name == "NWL23.klv2"
