"""Collecteur Spook — module interne de sentinel_report.

Lit les issues du repair registry de HA filtrées sur le domaine "spook"
et les dépose dans hass.data[DATA_KEY_SPOOK].
Lecture seule — ne modifie jamais le code de Spook.
"""
from __future__ import annotations

import logging
import re
from typing import Any

from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from ..const import DATA_KEY_SPOOK

_LOGGER = logging.getLogger(__name__)

_SPOOK_DOMAIN = "spook"
_MAX_VALUE_LENGTH = 200

# Placeholders sans interet pour le rapport (liens, aide)
_IGNORED_PLACEHOLDERS = {"url", "learn_more_url", "edit"}


_UNSUB_KEY = "sentinel_report_spook_unsubs"


def _normalize_severity(severity: Any) -> str:
    """Normaliser la sévérité en 'error' ou 'warning'."""
    if severity is None:
        return "warning"
    raw = severity.value if hasattr(severity, "value") else str(severity)
    raw = raw.lower()
    if raw in ("error", "critical"):
        return "error"
    return "warning"


def _flatten_placeholder(value: str) -> str:
    """Aplatir une valeur de placeholder multi-lignes en une seule ligne.

    Spook génère certains placeholders en liste markdown.
    Dans Spook 5.1.0, certaines listes incluent des tokens supplémentaires
    comme le domaine de l'appareil (ex: `light.salon`, `mqtt`). On filtre
    les tokens qui ne contiennent pas de '.' car ce sont des domaines HA seuls.
    """
    value = str(value)
    tokens = re.findall(r"`([^`]+)`", value)
    if tokens:
        meaningful = [t for t in tokens if "." in t or "/" in t or " " in t]
        return ", ".join(meaningful if meaningful else tokens)
    flat = re.sub(r"\s*\n\s*-\s*", ", ", value.strip())
    flat = re.sub(r"^-\s*", "", flat)
    # Toute valeur restante tient sur une seule ligne, longueur bornee.
    flat = re.sub(r"\s+", " ", flat).strip()
    if len(flat) > _MAX_VALUE_LENGTH:
        flat = flat[: _MAX_VALUE_LENGTH - 1].rstrip() + "…"
    return flat


def _build_label(key: str, placeholders: dict[str, str]) -> str:
    """Construire un label lisible sur une seule ligne depuis les placeholders."""
    if not placeholders:
        return f"[{key}]"

    preferred_order = [
        "integration",   # dead_entities
        "domain",        # unused_blueprints (automation/script)
        "blueprint",     # unused_blueprints
        "dashboard",     # lovelace repairs
        "automation",    # automation repairs
        "script",        # script repairs
        "token",         # stale_access_tokens
        "owner",         # stale_access_tokens
        "last_active",   # stale_access_tokens
        "entity_id",     # script/automation service references
    ]
    list_keys = {
        "entities",     # lovelace + script + automation entity refs
        "services",     # script/automation service refs
        "integrations", # integration repairs
        "blueprints",   # unused blueprints
        "areas",        # lovelace area refs (v5.1.0)
        "resources",    # lovelace missing resources (v5.1.0)
        "triggers",     # script/automation trigger refs (v5.1.0)
        "conditions",   # script/automation condition refs (v5.1.0)
    }

    parts = [f"[{key}]"]
    for k in preferred_order:
        if k in placeholders:
            parts.append(f"{k}: {placeholders[k]}")
    for k in sorted(placeholders.keys()):
        if k in list_keys:
            parts.append(f"{k}: {_flatten_placeholder(placeholders[k])}")
    # Filet de securite : tout autre placeholder non vide est affiche, pour qu'une
    # issue Spook ne se reduise jamais a son seul identifiant (ex: empty_areas -> area).
    known = set(preferred_order) | list_keys | _IGNORED_PLACEHOLDERS
    for k in sorted(placeholders.keys()):
        if k in known:
            continue
        flat = _flatten_placeholder(placeholders[k])
        if flat:
            parts.append(f"{k}: {flat}")

    return " — ".join(parts)


def _collect_issues(hass: HomeAssistant) -> list[dict]:
    """Lire les issues Spook depuis le repair/issue registry de HA."""
    issues = []
    try:
        registry = ir.async_get(hass)
        for issue in registry.issues.values():
            if issue.domain != _SPOOK_DOMAIN:
                continue
            # Ignorer les entrées "fantômes" : au démarrage, HA recharge depuis son
            # stockage les issues non persistantes avec active=False, sans clé de
            # traduction ni placeholders (l'interface Repairs les masque aussi).
            if not getattr(issue, "active", True):
                continue
            if issue.dismissed_version is not None:
                continue

            placeholders = dict(issue.translation_placeholders or {})
            key = issue.translation_key or issue.issue_id
            severity = _normalize_severity(issue.severity)
            label = _build_label(key, placeholders)

            issues.append(
                {
                    "issue_id":   issue.issue_id,
                    "domain":     issue.domain,
                    "severity":   severity,
                    "label":      label,
                    "is_fixable": issue.is_fixable,
                }
            )
    except Exception as exc:  # noqa: BLE001
        _LOGGER.warning("collecteur spook : impossible de lire le issue registry : %s", exc)
    return issues


async def async_setup(hass: HomeAssistant) -> None:
    """Initialiser le collecteur Spook.

    Appelé depuis sentinel_report.async_setup_entry si Spook est disponible.
    Pas de collecte immédiate — le issue_registry de Spook n'est pas encore
    peuplé au moment du setup. La vraie collecte se fait sur homeassistant_started.
    """
    # Initialiser à liste vide — DATA_KEY_SPOOK != None signale que le collecteur est actif
    hass.data[DATA_KEY_SPOOK] = []
    _LOGGER.debug("collecteur spook : initialisé, collecte différée au démarrage.")

    async def _refresh(_event: Any = None) -> None:
        hass.data[DATA_KEY_SPOOK] = _collect_issues(hass)
        _LOGGER.debug(
            "collecteur spook : %d issue(s) collectée(s)",
            len(hass.data[DATA_KEY_SPOOK]),
        )

    # Un rechargement de l'entrée (changement d'options) ne ré-émet pas
    # homeassistant_started : on se désabonne de l'instance précédente et, si HA
    # tourne déjà, on collecte tout de suite.
    for unsub in hass.data.pop(_UNSUB_KEY, []):
        unsub()
    unsubs: list = []
    hass.data[_UNSUB_KEY] = unsubs

    @callback
    def _on_registry_updated(event: Any) -> None:
        hass.async_create_task(_refresh())

    async def _start() -> None:
        await _refresh()
        unsubs.append(hass.bus.async_listen("repairs_issue_registry_updated", _on_registry_updated))

    async def _on_started(_event: Any) -> None:
        await _start()

    if hass.state == CoreState.running:
        await _start()
    else:
        unsubs.append(hass.bus.async_listen_once("homeassistant_started", _on_started))
    _LOGGER.info("collecteur spook : initialisé.")
