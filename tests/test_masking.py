"""Masquage des données sensibles (0.7.5)."""
from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.sentinel_report import _do_generate
from custom_components.sentinel_report.const import ALERT_ON_RESTART_FAIL
from custom_components.sentinel_report.masking import (
    MASK_EMAIL,
    MASK_GPS,
    MASK_IP,
    MASK_MAC,
    MASK_PHONE,
    MASK_SECRET,
    mask_text,
)

PHONE = "notify.mobile_app_pixel_9"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Compte jean.dupont@exemple.fr (netatmo)", f"Compte {MASK_EMAIL} (netatmo)"),
        ("a+tag@sub.domaine.org", MASK_EMAIL),
        ("Hôte 192.168.1.20 et 10.0.0.1", f"Hôte {MASK_IP} et {MASK_IP}"),
        ("fe80::1", MASK_IP),
        ("2001:db8:85a3:0:0:8a2e:370:7334", MASK_IP),
        ("aa:bb:cc:dd:ee:ff", MASK_MAC),
        ("AA-BB-CC-DD-EE-FF", MASK_MAC),
        ("00:12:4b:00:2a:50:b1:48", MASK_MAC),
        ("lat: 47.7482, lon: -3.3702", f"lat: {MASK_GPS}, lon: {MASK_GPS}"),
        ("47.748200, -3.370200", MASK_GPS),
        ("06 12 34 56 78", MASK_PHONE),
        ("06.12.34.56.78", MASK_PHONE),
        ("+33 6 12 34 56 78", MASK_PHONE),
        ("0033 6 12 34 56 78", MASK_PHONE),
        ("https://user:pa55@host.local/x", f"https://{MASK_SECRET}@host.local/x"),
        ("token=abc123def456", f"token={MASK_SECRET}"),
        ("password: hunter2", f"password: {MASK_SECRET}"),
        ("api_key: 'XYZ-9'", f"api_key: {MASK_SECRET}"),
        ("ghp_abcdefghijklmnopqrstuvwxyz0123456789", MASK_SECRET),
        ("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abcdefghijk", MASK_SECRET),
    ],
)
def test_masks(raw, expected):
    assert mask_text(raw) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Generated: 2026-11-28 22:23:37",
        "since 2026-10-27 05:40:35",
        "Version : 0.7.5",
        "Cassant dans HA 2027.1.0",
        "version 2026.11.3",
        "sensor.0x00124b002a50b148_humidity",
        "devices: 3e4dc986ac0c78b94eb5a693e7a986b5",
        "Plafonnier Enfants Osram (mqtt) — unavailable",
        "[ERROR] [backup_checkup/automatic_backup_failed] — attempt: 2026-11-28 09:28:19",
        "heure 12:30 et 22:23:37",
        "",
    ],
)
def test_keeps_useful_text(text):
    assert mask_text(text) == text


def test_real_report_is_unchanged():
    report = (
        "==========================================\n"
        "  HA SENTINEL REPORT\n  Version : 0.7.5\n  Generated: 2026-11-28 22:23:37\n"
        "--- SENTINEL PROBLEMS (1) ---\n  [DEVICES]\n"
        "  [ERROR] Hue Ampoule Mathieu (hue) — unavailable since 2026-11-28 22:20:37\n"
        "           → Failures: 1\n"
    )
    assert mask_text(report) == report


def test_module_has_no_home_assistant_import():
    path = Path(importlib.util.find_spec("custom_components.sentinel_report.masking").origin)
    assert "homeassistant" not in path.read_text(encoding="utf-8")


# ── Branchement dans la génération ───────────────────────────────────────────

def _opts(**extra):
    opts = {
        "include_warnings": True, "keep_history": True, "include_ha_repairs": False,
        "notify": False, "notify_threshold": "errors_only", "purge_mode": "disabled",
        "purge_keep_files": 30, "purge_keep_days": 30, "report_path": "/share",
        "admin_notify_target": None, "companion_alerts": [],
    }
    opts.update(extra)
    return opts


async def _generate(opts, **kwargs):
    hass = MagicMock()
    hass.data = {
        "sentinel_report_sentinel": [
            {"name": "Compte marie@exemple.fr", "domain": "netatmo", "severity": "error",
             "state": "setup_error", "reason": "ip 192.168.1.5", "failure_count": 1}
        ]
    }
    written = []
    hass.async_add_executor_job = AsyncMock(
        side_effect=lambda fn, *a: written.append((fn.__name__, a)) or None
    )
    with patch("custom_components.sentinel_report.async_dispatcher_send"), patch(
        "custom_components.sentinel_report.DATA_KEY_SENTINEL", "sentinel_report_sentinel"
    ):
        await _do_generate(hass, "/share/sentinel_report.txt", opts, **kwargs)
    return written


async def test_report_and_archive_are_masked_by_default():
    written = await _generate(_opts())
    # write_report(chemin, contenu) ; write_history(dossier, sous-dossier, contenu, date)
    contents = [a[1] if name == "write_report" else a[2]
                for name, a in written if name in ("write_report", "write_history")]
    assert len(contents) == 2
    for content in contents:
        assert "marie@exemple.fr" not in content
        assert "192.168.1.5" not in content
        assert MASK_EMAIL in content
        assert MASK_IP in content


async def test_masking_can_be_disabled():
    written = await _generate(_opts(mask_sensitive=False))
    report = next(a[1] for name, a in written if name == "write_report")
    assert "marie@exemple.fr" in report


async def test_notification_name_is_masked():
    opts = _opts(admin_notify_target=PHONE, companion_alerts=[ALERT_ON_RESTART_FAIL])
    with patch(
        "custom_components.sentinel_report._send_companion_notification", new=AsyncMock()
    ) as send:
        await _generate(
            opts,
            alert_type=ALERT_ON_RESTART_FAIL,
            stability_context={"name": "marie@exemple.fr", "cycles": 3, "duration": "4 min"},
        )
    context = send.call_args.args[4]
    assert context["name"] == MASK_EMAIL
    assert context["cycles"] == 3
