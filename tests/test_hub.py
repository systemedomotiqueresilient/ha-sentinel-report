"""Branchement de Sentinel Report au Hub SDR (0.7.6).

Le socle hub_sdr/ est copié à l'identique depuis ha-sdr (0.3.0, CHANGELOG_hub_sdr.md) :
les empreintes SHA-256 sont vérifiées ici. Pas de fixture `hass` : des mocks, comme
les autres tests de ce dépôt.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.exceptions import Unauthorized

from custom_components.sentinel_report import _do_generate, hub
from custom_components.sentinel_report.const import (
    DATA_KEY_LAST_REPORT,
    DOMAIN,
    VERSION,
)
from custom_components.sentinel_report.masking import MASK_EMAIL

COMPONENT = Path(hub.__file__).parent

# SHA-256 de hub_sdr 0.3.0 (ha-sdr, b55304c, CHANGELOG_hub_sdr.md).
HUB_SHA256 = {
    "__init__.py": "57e76ac18bb5913da01bdf6d8ea7c943a27443eea78069e5253e5a8873fbb99e",
    "www/hub-sdr-panel.js": "76e541bf05d2cb5162ae5d09c26d599e4449c522dea5737c7b166136fdf00d15",
    "www/companion.html": "34a03df7f14f3a1c7012d75d4c8a8857b5bda600e9a925ba615c0478b2f92c8f",
    "www/qrcode-generator.mjs": "ea91d7118a5395289170da848b7c6758b996163bfbccf312591ab65a4911b7c0",
    "www/grouping_fr.svg": "74a5ad2ea72f034fab66413fbbc14d3c2fa5b440c8b547b45f6f84e7e2e1b121",
    "www/grouping_en.svg": "7fbb14efa8b897d9a44223e24ed16af3aa63292776762a6c958fafb42ab2e4ac",
}


def _hass(language="fr", **data):
    hass = MagicMock()
    hass.config.language = language
    hass.data = dict(data)
    return hass


def _last(**extra):
    last = {
        "total": 0, "sentinel_errors": 0, "sentinel_warnings": 0, "spook_issues": 0,
        "ha_repairs": 0, "spook_available": False, "last_generated": "2026-11-29 10:00:00",
        "report_path": "/share/sentinel_report.txt", "content": "RAPPORT", "initializing": False,
    }
    last.update(extra)
    return last


# ── Socle copié à l'identique ────────────────────────────────────────────────

@pytest.mark.parametrize(("name", "sha"), sorted(HUB_SHA256.items()))
def test_hub_sdr_copy_is_identical(name, sha):
    data = (COMPONENT / "hub_sdr" / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha


def test_hub_core_version():
    text = (COMPONENT / "hub_sdr" / "__init__.py").read_text(encoding="utf-8")
    assert 'HUB_CORE_VERSION = "0.3.0"' in text
    assert (COMPONENT / "hub_sdr" / "www" / "hub-sdr-panel.js").read_text(
        encoding="utf-8"
    ).count("0.3.0") >= 1


def test_panel_never_uses_inner_html():
    assert "innerHTML" not in (COMPONENT / "www" / "panel.js").read_text(encoding="utf-8")


def test_panel_declares_its_element():
    js = (COMPONENT / "www" / "panel.js").read_text(encoding="utf-8")
    assert 'const ELEMENT = "sentinel-report-panel"' in js
    assert hub.descriptor()["element"] == "sentinel-report-panel"


# ── Descripteur de la brique ─────────────────────────────────────────────────

def test_descriptor():
    d = hub.descriptor()
    assert d["domain"] == DOMAIN == "sentinel_report"
    assert d["admin_only"] is True
    assert d["config_panel"] is False  # l'intégration a un options flow
    assert d["sections"] == []
    assert d["legacy_url"] == "sentinel-report"
    assert d["module_url"] == f"/sentinel_report_static/panel.js?v={VERSION}"
    assert d["version"] == VERSION
    assert d["status_command"] == "sentinel_report/hub_status"
    assert d["api"] == "sentinel_report_api v1"


def test_descriptor_complements():
    by_id = {c["id"]: c for c in hub.descriptor()["complements"]}
    assert by_id["sentinel"]["required"] is True
    assert by_id["sentinel"]["domain"] == "sentinel"
    assert not by_id["spook"].get("required")
    for complement in by_id.values():
        assert complement["repository"].count("/") == 1
        assert set(complement["description"]) == {"fr", "en"}


def test_companion_is_not_a_complement():
    # L'application Companion est recommandée par le hub (décision de Mathieu).
    assert all(c.get("domain") != "mobile_app" for c in hub.descriptor()["complements"])


# ── État et rapport ──────────────────────────────────────────────────────────

def test_status_without_report():
    assert hub.status_payload(_hass())["state"] == "todo"
    assert hub.status_payload(_hass("en"))["text"] == "No report yet"


def test_status_initializing():
    hass = _hass(**{DATA_KEY_LAST_REPORT: _last(initializing=True, sentinel_errors=2, total=2)})
    assert hub.status_payload(hass)["state"] == "todo"


@pytest.mark.parametrize(
    ("extra", "state", "text"),
    [
        ({}, "ok", "Aucun problème"),
        ({"total": 3, "spook_issues": 3}, "warning", "3 problèmes à examiner"),
        ({"total": 1, "ha_repairs": 1}, "warning", "1 problème à examiner"),
        ({"total": 2, "sentinel_errors": 2}, "error", "2 erreurs Sentinel"),
        ({"total": 1, "sentinel_errors": 1}, "error", "1 erreur Sentinel"),
    ],
)
def test_status_from_counts(extra, state, text):
    result = hub.status_payload(_hass(**{DATA_KEY_LAST_REPORT: _last(**extra)}))
    assert result == {"state": state, "text": text}


def test_status_english():
    hass = _hass("en", **{DATA_KEY_LAST_REPORT: _last(total=2, sentinel_errors=2)})
    assert hub.status_payload(hass)["text"] == "2 Sentinel errors"


def test_report_payload_without_report():
    payload = hub.report_payload(_hass())
    assert payload["generated"] is None
    assert payload["report"] == ""
    assert payload["counts"]["total"] == 0
    assert payload["masked"] is True
    assert payload["version"] == VERSION


def test_report_payload_with_report():
    hass = _hass(**{
        DATA_KEY_LAST_REPORT: _last(total=4, sentinel_errors=1, spook_available=True),
        DOMAIN: {"mask_sensitive": False, "full_path": "/share/sentinel_report.txt"},
    })
    payload = hub.report_payload(hass)
    assert payload["generated"] == "2026-11-29 10:00:00"
    assert payload["report"] == "RAPPORT"
    assert payload["counts"]["total"] == 4
    assert payload["counts"]["spook_available"] is True
    assert payload["masked"] is False
    assert payload["report_path"] == "/share/sentinel_report.txt"


# ── Commandes WebSocket ──────────────────────────────────────────────────────

def _connection(admin=True):
    connection = MagicMock()
    connection.user.is_admin = admin
    return connection


def test_ws_report_for_admin():
    hass, connection = _hass(**{DATA_KEY_LAST_REPORT: _last()}), _connection()
    hub._ws_report(hass, connection, {"id": 7, "type": "sentinel_report/report"})
    result = connection.send_result.call_args.args
    assert result[0] == 7
    assert result[1]["report"] == "RAPPORT"


def test_ws_commands_refuse_non_admin():
    hass = _hass(**{DATA_KEY_LAST_REPORT: _last()})
    for handler in (hub._ws_status, hub._ws_report):
        connection = _connection(admin=False)
        with pytest.raises(Unauthorized):
            handler(hass, connection, {"id": 1, "type": "x"})
        connection.send_result.assert_not_called()


async def test_ws_generate_runs_the_service_and_returns_the_report():
    hass = _hass(**{DATA_KEY_LAST_REPORT: _last()})
    hass.services.has_service.return_value = True
    hass.services.async_call = AsyncMock()
    connection = _connection()
    await hub.async_generate(hass, connection, {"id": 3, "type": "sentinel_report/generate"})
    hass.services.async_call.assert_awaited_once_with(DOMAIN, "generate", blocking=True)
    assert connection.send_result.call_args.args[1]["report"] == "RAPPORT"


async def test_ws_generate_when_not_loaded():
    hass = _hass()
    hass.services.has_service.return_value = False
    connection = _connection()
    await hub.async_generate(hass, connection, {"id": 3, "type": "sentinel_report/generate"})
    connection.send_error.assert_called_once()
    connection.send_result.assert_not_called()


def test_ws_generate_refuses_non_admin():
    hass = _hass()
    hass.services.async_call = AsyncMock()
    connection = _connection(admin=False)
    with pytest.raises(Unauthorized):
        hub._ws_generate(hass, connection, {"id": 3, "type": "sentinel_report/generate"})
    hass.services.async_call.assert_not_called()
    connection.send_result.assert_not_called()


# ── Inscription dans le hub ──────────────────────────────────────────────────

async def test_setup_serves_static_once_registers_commands_and_brick():
    hass = _hass()
    hass.http.async_register_static_paths = AsyncMock()
    entry = MagicMock()
    with patch.object(hub.hub_sdr, "async_register_brick", new=AsyncMock()) as register, patch.object(
        hub.websocket_api, "async_register_command"
    ) as command:
        await hub.async_setup(hass, entry)
        await hub.async_setup(hass, entry)  # rechargement : pas de second enregistrement
    hass.http.async_register_static_paths.assert_awaited_once()
    config = hass.http.async_register_static_paths.call_args.args[0][0]
    assert config.url_path == "/sentinel_report_static"
    assert (Path(config.path) / "panel.js").is_file()
    assert {call.args[1] for call in command.call_args_list} == {
        "sentinel_report/hub_status", "sentinel_report/report", "sentinel_report/generate",
    }
    assert register.await_count == 2
    assert register.call_args.args[1] is entry
    assert register.call_args.args[2]["domain"] == DOMAIN


async def test_unload_and_remove_go_through_the_hub():
    hass, entry = _hass(), MagicMock()
    with patch.object(hub.hub_sdr, "async_unregister_brick", new=AsyncMock()) as unregister, patch.object(
        hub.hub_sdr, "async_remove_brick", new=AsyncMock()
    ) as remove:
        await hub.async_unload(hass, entry)
        await hub.async_remove(hass, entry)
    unregister.assert_awaited_once_with(hass, entry)
    remove.assert_awaited_once_with(hass, entry)


async def test_repairs_default_to_a_confirm_flow():
    from homeassistant.components.repairs import ConfirmRepairFlow

    from custom_components.sentinel_report import repairs

    with patch.object(repairs.hub_sdr, "async_create_fix_flow", new=AsyncMock(return_value=None)):
        flow = await repairs.async_create_fix_flow(MagicMock(), "autre", None)
    assert isinstance(flow, ConfirmRepairFlow)
    sentinel = object()
    with patch.object(repairs.hub_sdr, "async_create_fix_flow", new=AsyncMock(return_value=sentinel)):
        assert await repairs.async_create_fix_flow(MagicMock(), "hub_sdr_grouping", {}) is sentinel


# ── La génération alimente la page ───────────────────────────────────────────

async def _generate(mask=True, initializing=False):
    hass = MagicMock()
    hass.data = {
        "sentinel_report_sentinel": [
            {"name": "Compte marie@exemple.fr", "domain": "netatmo", "severity": "error",
             "state": "setup_error", "failure_count": 1}
        ]
    }
    hass.async_add_executor_job = AsyncMock()
    opts = {
        "include_warnings": True, "keep_history": False, "include_ha_repairs": False,
        "notify": False, "notify_threshold": "errors_only", "purge_mode": "disabled",
        "purge_keep_files": 30, "purge_keep_days": 30, "report_path": "/share",
        "admin_notify_target": None, "companion_alerts": [], "mask_sensitive": mask,
    }
    with patch("custom_components.sentinel_report.async_dispatcher_send"), patch(
        "custom_components.sentinel_report.DATA_KEY_SENTINEL", "sentinel_report_sentinel"
    ), patch("custom_components.sentinel_report._is_initializing", return_value=initializing):
        await _do_generate(hass, "/share/sentinel_report.txt", opts)
    return hass.data[DATA_KEY_LAST_REPORT]


async def test_generation_keeps_the_masked_report_for_the_page():
    last = await _generate()
    assert MASK_EMAIL in last["content"]
    assert "marie@exemple.fr" not in last["content"]
    assert last["sentinel_errors"] == 1
    assert last["total"] == 1
    assert last["initializing"] is False
    assert last["last_generated"]


async def test_generation_flags_the_startup_window():
    assert (await _generate(initializing=True))["initializing"] is True


async def test_page_text_respects_the_masking_option():
    last = await _generate(mask=False)
    assert "marie@exemple.fr" in last["content"]


# ── Fichiers de configuration ────────────────────────────────────────────────

def test_manifest_dependencies_for_the_hub():
    manifest = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))
    assert {"http", "websocket_api", "sentinel"} <= set(manifest["dependencies"])
    assert {"frontend", "repairs"} <= set(manifest["after_dependencies"])


@pytest.mark.parametrize("name", ["strings.json", "translations/fr.json", "translations/en.json"])
def test_grouping_issue_is_translated(name):
    data = json.loads((COMPONENT / name).read_text(encoding="utf-8"))
    issue = data["issues"]["hub_sdr_grouping"]
    assert issue["title"] == "{title}"
    assert issue["fix_flow"]["step"]["confirm"]["description"] == "{description}"
