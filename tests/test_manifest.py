"""Le manifest suit le modèle commun des intégrations SDR (ha-sdr, manifest/).

tools/check_manifest.py est copié à l'identique depuis ha-sdr (commit 74310a8).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

from custom_components.sentinel_report.const import HA_REPAIRS_EXCLUDED_DOMAINS

ROOT = Path(__file__).resolve().parent.parent


def _load_checker():
    spec = importlib.util.spec_from_file_location(
        "check_manifest", ROOT / "tools" / "check_manifest.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_manifest_is_conform():
    checker = _load_checker()
    manifest_path = ROOT / "custom_components" / "sentinel_report" / "manifest.json"
    assert checker.main(["check_manifest.py", str(manifest_path), str(ROOT / "VERSION")]) == 0


def test_manifest_has_a_marketplace_category():
    import json

    manifest = json.loads(
        (ROOT / "custom_components" / "sentinel_report" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert manifest["categories"] == ["computers_network.monitoring"]


def test_marketplace_repairs_are_excluded_like_hacs():
    assert {"hacs", "marketplace"} <= HA_REPAIRS_EXCLUDED_DOMAINS
