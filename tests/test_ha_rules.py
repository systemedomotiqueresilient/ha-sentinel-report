"""Alignement sur les règles de HA (2026-12-04) : plancher commun, traductions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "custom_components" / "sentinel_report"


def test_no_strings_json():
    assert not (COMPONENT / "strings.json").exists()


def test_translations_complete_and_same_keys():
    def keys(d, p=""):
        out = set()
        for k, v in d.items():
            out |= keys(v, f"{p}{k}.") if isinstance(v, dict) else {f"{p}{k}"}
        return out

    en = json.loads((COMPONENT / "translations/en.json").read_text(encoding="utf-8"))
    fr = json.loads((COMPONENT / "translations/fr.json").read_text(encoding="utf-8"))
    assert keys(en) == keys(fr)


def test_homeassistant_floor():
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))
    assert hacs["homeassistant"] == "2026.3.0"


def test_readme_marketplace_markers_balanced():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert text.count("ha-marketplace:exclude-start") == text.count("ha-marketplace:exclude-end") == 2


def test_both_readmes_have_same_headings_and_balanced_markers():
    english = (ROOT / "README.md").read_text(encoding="utf-8")
    french = (ROOT / "README.fr.md").read_text(encoding="utf-8")
    for text in (english, french):
        assert text.count("ha-marketplace:exclude-start") == text.count("ha-marketplace:exclude-end") == 2
    def levels(text):
        return [line.split(" ", 1)[0] for line in text.splitlines() if line.startswith("#")]
    assert levels(english) == levels(french)
    assert "README.fr.md" in english and "README.md" in french
