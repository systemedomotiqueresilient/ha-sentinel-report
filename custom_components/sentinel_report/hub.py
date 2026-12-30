"""Branchement de Sentinel Report au Hub SDR (panneau latéral unifié des intégrations SDR).

Le socle ``hub_sdr/`` est copié à l'identique depuis le dépôt ha-sdr (jamais modifié ici).
Ce module décrit la brique « Sentinel Report » : une page « Rapport » réservée aux
administrateurs (le rapport cite des noms d'appareils et de comptes), un état pour la vue
d'ensemble du hub, et les compléments (Sentinel requis, Spook facultatif).

Toutes les commandes WebSocket sont réservées aux administrateurs.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback

from . import hub_sdr
from .const import DATA_KEY_LAST_REPORT, DOMAIN, VERSION

STATIC_URL = "/sentinel_report_static"
DATA_KEY_STATIC = "sentinel_report_static_registered"

WS_STATUS = f"{DOMAIN}/hub_status"
WS_REPORT = f"{DOMAIN}/report"
WS_GENERATE = f"{DOMAIN}/generate"


def _lang(hass: HomeAssistant) -> str:
    return "fr" if str(hass.config.language).startswith("fr") else "en"


def report_payload(hass: HomeAssistant) -> dict[str, Any]:
    """Dernier rapport généré depuis le démarrage (texte déjà masqué si l'option est active)."""
    last = hass.data.get(DATA_KEY_LAST_REPORT)
    conf = hass.data.get(DOMAIN) or {}
    payload: dict[str, Any] = {
        "version": VERSION,
        "generated": None,
        "initializing": False,
        "masked": bool(conf.get("mask_sensitive", True)),
        "report_path": conf.get("full_path", ""),
        "counts": {
            "total": 0,
            "sentinel_errors": 0,
            "sentinel_warnings": 0,
            "spook_issues": 0,
            "ha_repairs": 0,
            "spook_available": False,
        },
        "report": "",
    }
    if last:
        payload["generated"] = last.get("last_generated")
        payload["initializing"] = bool(last.get("initializing"))
        payload["report"] = last.get("content", "")
        for key in payload["counts"]:
            payload["counts"][key] = last.get(key, payload["counts"][key])
    return payload


def status_payload(hass: HomeAssistant) -> dict[str, str]:
    """État de la carte de la vue d'ensemble : ok, todo, warning ou error."""
    fr = _lang(hass) == "fr"
    data = report_payload(hass)
    counts = data["counts"]
    if data["generated"] is None:
        return {
            "state": "todo",
            "text": "Aucun rapport pour l'instant" if fr else "No report yet",
        }
    if data["initializing"]:
        return {
            "state": "todo",
            "text": "Démarrage en cours, résultat non définitif"
            if fr
            else "Starting up, result not final",
        }
    errors = counts["sentinel_errors"]
    total = counts["total"]
    if errors:
        text = (
            f"{errors} erreur{'s' if errors > 1 else ''} Sentinel"
            if fr
            else f"{errors} Sentinel error{'s' if errors > 1 else ''}"
        )
        return {"state": "error", "text": text}
    if total:
        text = (
            f"{total} problème{'s' if total > 1 else ''} à examiner"
            if fr
            else f"{total} issue{'s' if total > 1 else ''} to review"
        )
        return {"state": "warning", "text": text}
    return {"state": "ok", "text": "Aucun problème" if fr else "No problem"}


@callback
@websocket_api.require_admin
def _ws_status(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    connection.send_result(msg["id"], status_payload(hass))


@callback
@websocket_api.require_admin
def _ws_report(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    connection.send_result(msg["id"], report_payload(hass))


async def async_generate(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Génère un rapport tout de suite (même action que sentinel_report.generate)."""
    if not hass.services.has_service(DOMAIN, "generate"):
        connection.send_error(msg["id"], "not_loaded", "Sentinel Report is not loaded")
        return
    await hass.services.async_call(DOMAIN, "generate", blocking=True)
    connection.send_result(msg["id"], report_payload(hass))


_ws_generate = websocket_api.require_admin(websocket_api.async_response(async_generate))


def descriptor() -> dict[str, Any]:
    """Descripteur de la brique (contrat hub_sdr_api v1)."""
    return {
        "domain": DOMAIN,
        "title": "Sentinel Report",
        "icon": "mdi:shield-alert",
        "legacy_url": "sentinel-report",
        "element": "sentinel-report-panel",
        "module_url": f"{STATIC_URL}/panel.js?v={VERSION}",
        "admin_only": True,
        "config_panel": False,  # l'intégration a un options flow
        "sections": [],
        "status_command": WS_STATUS,
        "api": "sentinel_report_api v1",
        "substack_url": "https://www.systemedomotiqueresilient.fr/integrations/sentinel-report/",
        "version": VERSION,
        "complements": [
            {
                "id": "sentinel",
                "section": {"fr": "Sources", "en": "Sources"},
                "name": "Sentinel",
                "description": {
                    "fr": "Surveille la santé des intégrations, des appareils et des applications.",
                    "en": "Watches the health of integrations, devices and apps.",
                },
                "required": True,
                "domain": "sentinel",
                "repository": "GuiPoM/ha-sentinel",
            },
            {
                "id": "spook",
                "section": {"fr": "Sources", "en": "Sources"},
                "name": "Spook",
                "description": {
                    "fr": "Facultatif : repère les références cassées dans les automatisations.",
                    "en": "Optional: finds broken references in automations.",
                },
                "domain": "spook",
                "repository": "frenck/spook",
            },
        ],
    }


async def async_setup(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Sert le panneau, déclare les commandes et inscrit la brique dans le hub."""
    if not hass.data.get(DATA_KEY_STATIC):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "www"), cache_headers=False)]
        )
        hass.data[DATA_KEY_STATIC] = True
    schema = websocket_api.BASE_COMMAND_MESSAGE_SCHEMA
    for name, handler in (
        (WS_STATUS, _ws_status),
        (WS_REPORT, _ws_report),
        (WS_GENERATE, _ws_generate),
    ):
        websocket_api.async_register_command(
            hass, name, handler, schema.extend({vol.Required("type"): name})
        )
    await hub_sdr.async_register_brick(hass, entry, descriptor())


async def async_unload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hub_sdr.async_unregister_brick(hass, entry)


async def async_remove(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hub_sdr.async_remove_brick(hass, entry)
