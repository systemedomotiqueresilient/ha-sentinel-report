"""Corrections de la revue du catalogue (2026-12-18)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from custom_components.sentinel_report.reporter import generate_report

COMPONENT = Path(__file__).resolve().parent.parent / "custom_components" / "sentinel_report"
ROOT = COMPONENT.parent.parent


def _sources():
    for path in COMPONENT.rglob("*.py"):
        if "hub_sdr" in path.parts or path.name == "admin_phone.py":
            continue  # modules communs recopiés tels quels
        yield path, path.read_text(encoding="utf-8")


def test_integration_never_touches_allowlist_external_dirs():
    for path, text in _sources():
        assert "allowlist_external_dirs" not in text, path


def test_translations_and_docs_do_not_promise_the_allowlist():
    for name in ("translations/en.json", "translations/fr.json"):
        assert "allowlist" not in (COMPONENT / name).read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Enregistrement automatique" not in readme
    assert "automatiquement ajouté" not in readme


def test_report_says_sentinel_is_unreadable_instead_of_all_clear():
    content, has_problems, _ = generate_report([], [], [], [], True, sentinel_unreadable=True)
    assert "Sentinel illisible" in content
    assert "All clear" not in content
    assert has_problems is False


def test_report_unchanged_when_sentinel_is_readable():
    content, _, _ = generate_report([], [], [], [], True)
    assert "illisible" not in content
    assert "All clear" in content
