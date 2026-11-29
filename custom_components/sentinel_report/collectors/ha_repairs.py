"""Collecteur HA Repairs — module interne de sentinel_report.

Lit toutes les issues du repair registry de Home Assistant (deprecated warnings,
configurations obsolètes, migrations en attente) en excluant le domaine "spook"
(géré par son propre collecteur) et les issues ignorées par l'utilisateur.

Permet de détecter proactivement les problèmes qui casseront une future
mise à jour de Home Assistant.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Any

from homeassistant.core import CoreState, HomeAssistant, callback

from ..const import DATA_KEY_HA_REPAIRS, HA_REPAIRS_EXCLUDED_DOMAINS

_LOGGER = logging.getLogger(__name__)

# Severités HA → label normalisé
_SEVERITY_MAP = {
    "error":    "error",
    "critical": "error",
    "warning":  "warning",
    "warn":     "warning",
}


_UNSUB_KEY = "sentinel_report_ha_repairs_unsubs"


def _normalize_severity(severity: Any) -> str:
    """Normaliser la sévérité HA en 'error' ou 'warning'."""
    if severity is None:
        return "warning"
    raw = severity.value if hasattr(severity, "value") else str(severity)
    return _SEVERITY_MAP.get(raw.lower(), "warning")


_ISO_TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")


def _format_value(value: Any) -> str:
    """Rendre un placeholder lisible.

    Les horodatages ISO 8601 (ex: 2026-10-25T09:09:43.740876+00:00) sont
    convertis en heure locale (AAAA-MM-JJ HH:MM:SS). Les valeurs multi-lignes
    (ex: un exemple YAML entre ```) sont ramenées sur une seule ligne.
    """
    text = str(value)
    if not _ISO_TIMESTAMP.match(text):
        text = re.sub(r"```(?:yaml|yml)?", " ", text)
        return re.sub(r"\s+", " ", text).strip()
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return text
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone()
    return parsed.strftime("%Y-%m-%d %H:%M:%S")


def _build_label(issue: Any) -> str:
    """Construire un label lisible pour une issue HA Repair."""
    domain = issue.domain or "homeassistant"
    key = issue.translation_key or issue.issue_id or "unknown"
    placeholders = dict(issue.translation_placeholders or {})

    # Construire une description lisible à partir des placeholders
    # Les issues HA Core ont souvent : integration, platform, config_key, url
    parts = [f"[{domain}/{key}]"]

    # Placeholders utiles dans l'ordre de priorité
    priority_keys = ["integration", "platform", "config_key", "name", "entity_id", "service", "error", "deprecated_behavior", "new_behavior", "domain", "integration_title"]
    for k in priority_keys:
        if k in placeholders:
            parts.append(f"{k}: {_format_value(placeholders[k])}")

    # Ajouter les clés restantes pertinentes
    # Exclure : URLs internes, ids techniques, clés déjà traitées
    skip_keys = set(priority_keys) | {"url", "learn_more_url", "issue_id", "edit"}
    for k, v in placeholders.items():
        if k not in skip_keys and v and len(str(v)) < 100:
            parts.append(f"{k}: {_format_value(v)}")

    return " — ".join(parts)


def _collect_issues(hass: HomeAssistant) -> list[dict]:
    """Lire les HA Repairs depuis l'issue registry."""
    issues = []
    try:
        from homeassistant.helpers import issue_registry as ir
        registry = ir.async_get(hass)

        for issue in registry.issues.values():
            # Exclure les domaines gérés par d'autres collecteurs
            if issue.domain in HA_REPAIRS_EXCLUDED_DOMAINS:
                continue
            # Ignorer les entrées "fantômes" : au démarrage, HA recharge depuis son
            # stockage les issues non persistantes avec active=False, sans clé de
            # traduction, sans placeholders et sans sévérité (l'interface Repairs
            # les masque aussi). Elles s'affichaient comme des WARNING sans détail.
            if not getattr(issue, "active", True):
                continue
            # Exclure les issues ignorées par l'utilisateur
            if issue.dismissed_version is not None:
                continue

            severity = _normalize_severity(issue.severity)
            label = _build_label(issue)

            issues.append(
                {
                    "issue_id":       issue.issue_id,
                    "domain":         issue.domain,
                    "severity":       severity,
                    "label":          label,
                    "is_fixable":     issue.is_fixable,
                    "breaks_in_ha":   getattr(issue, "breaks_in_ha_version", None),
                    "learn_more_url": (issue.translation_placeholders or {}).get(
                        "learn_more_url", ""
                    ) if issue.translation_placeholders else "",
                }
            )
            _LOGGER.debug(
                "collecteur ha_repairs : issue — %s/%s | sévérité: %s | breaks_in: %s",
                issue.domain,
                issue.issue_id,
                severity,
                getattr(issue, "breaks_in_ha_version", "?"),
            )

    except Exception as exc:  # noqa: BLE001
        _LOGGER.warning(
            "collecteur ha_repairs : impossible de lire le issue registry : %s", exc
        )

    # Trier : errors en premier, puis par domaine
    issues.sort(key=lambda x: (0 if x["severity"] == "error" else 1, x["domain"]))
    return issues


async def async_setup(hass: HomeAssistant) -> None:
    """Initialiser le collecteur HA Repairs.

    Toujours disponible — ne dépend d'aucune intégration tierce.
    Collecte différée au homeassistant_started pour que le registry soit complet.
    """
    # Initialiser à liste vide pour signaler que le collecteur est actif
    hass.data[DATA_KEY_HA_REPAIRS] = []
    _LOGGER.debug("collecteur ha_repairs : initialisé, collecte différée.")

    async def _refresh(_event: Any = None) -> None:
        hass.data[DATA_KEY_HA_REPAIRS] = _collect_issues(hass)
        _LOGGER.debug(
            "collecteur ha_repairs : %d issue(s) collectée(s)",
            len(hass.data[DATA_KEY_HA_REPAIRS]),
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
    _LOGGER.info("collecteur ha_repairs : initialisé.")
