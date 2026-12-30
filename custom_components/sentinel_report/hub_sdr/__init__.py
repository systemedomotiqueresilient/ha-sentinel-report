"""Hub SDR : socle commun du panneau latéral unifié des intégrations SDR.

HUB_CORE_VERSION = "0.3.3"

Ce dossier est copié À L'IDENTIQUE dans chaque intégration SDR, sous
custom_components/<domaine>/hub_sdr/. Une intégration personnalisée ne peut pas
dépendre d'une autre (HACS n'installe pas les dépendances) : chaque brique
embarque donc le socle, et le hub se forme dès que deux briques sont
installées. Toute modification se fait dans le dépôt ha-sdr, jamais dans une
intégration, et monte HUB_CORE_VERSION.

Fonctionnement (spec « 03 – Spec commune : socle hub_sdr ») :
- Chaque brique s'inscrit avec async_register_brick dans async_setup_entry et
  se retire avec async_unregister_brick dans async_unload_entry.
- L'état partagé vit dans hass.data["hub_sdr"], en dicts et listes simples.
  Chaque copie du socle est un module Python distinct : on n'y range jamais
  d'instance d'une classe du socle, seulement des fonctions et des données.
- La copie dont HUB_CORE_VERSION est la plus haute fournit l'implémentation
  (hass.data["hub_sdr"]["impl"]) et le JavaScript du panneau.
- Une seule brique : son entrée de menu garde son nom. Deux briques ou plus :
  une réparation propose de les regrouper sous « Hub SDR » ; rien ne change
  avant que l'utilisateur la valide.
- Le socle n'écrit jamais dans une autre intégration. Le téléphone admin de
  chaque brique est seulement lu (affichage des réglages communs).
"""

from __future__ import annotations

from datetime import timedelta
import logging
from pathlib import Path
from typing import Any, Final

from homeassistant.components import frontend, persistent_notification, websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HassJob, HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store
from homeassistant.loader import (
    DATA_CUSTOM_COMPONENTS,
    IntegrationNotLoaded,
    async_get_loaded_integration,
)
from homeassistant.util import dt as dt_util
import voluptuous as vol

try:  # Repairs est toujours présent dans HA, mais reste facultatif ici.
    from homeassistant.components.repairs import RepairsFlow
except ImportError:  # pragma: no cover
    from homeassistant.data_entry_flow import FlowHandler as RepairsFlow

HUB_CORE_VERSION: Final = "0.3.3"

_LOGGER = logging.getLogger(__name__)

DATA_KEY: Final = "hub_sdr"
SCHEMA_VERSION: Final = 1
STORE_KEY: Final = "hub_sdr"
STORE_VERSION: Final = 1

HUB_URL: Final = "hub-sdr"
HUB_ICON: Final = "mdi:hub"
HUB_TITLE: Final = "Hub SDR"
PANEL_ELEMENT: Final = "hub-sdr-panel"
STATIC_PREFIX: Final = "/hub_sdr_static"
SUBSTACK_URL: Final = "https://systemedomotiqueresilient.substack.com"
GITHUB_URL: Final = "https://github.com/systemedomotiqueresilient"
SITE_URL: Final = "https://www.systemedomotiqueresilient.fr/"
# Lien d'installation : ouvre le dépôt dans HACS, ou dans le Marketplace depuis
# HA 2026.11 (« les boutons faits pour HACS ouvrent le dépôt dans le Marketplace »).
INSTALL_URL: Final = (
    "https://my.home-assistant.io/redirect/hacs_repository/"
    "?owner={owner}&repository={repo}&category=integration"
)

ISSUE_GROUPING: Final = "hub_sdr_grouping"
NOTIF_GROUPED: Final = "hub_sdr_grouped"
NOTIF_JOINED: Final = "hub_sdr_joined"

WS_BRICKS: Final = "hub_sdr/bricks"
WS_SETTINGS: Final = "hub_sdr/settings"

# Délai de regroupement des changements : au démarrage, les briques arrivent
# dans un ordre quelconque ; on n'applique les panneaux qu'une fois au calme.
APPLY_DELAY: Final = 1.0

ADMIN_TARGET_SUFFIX: Final = "_admin_notify_target"
ATTR_NOTIFY_SERVICE: Final = "notify_service"

_WWW: Final = Path(__file__).parent / "www"

_DEFAULT_SETTINGS: Final = {
    "grouped": False,
    "show_in_sidebar": True,
    "known": [],
    "star_prompt": {},
}
# Invitation à mettre une étoile sur GitHub (0.3.3) : montrée à un administrateur sur la
# page d'une brique installée depuis au moins STAR_DELAY, jusqu'à ce qu'il clique l'un
# des deux boutons. Réponse gardée par utilisateur et par brique dans .storage/hub_sdr.
STAR_DELAY: Final = timedelta(days=7)
WS_STAR: Final = "hub_sdr/star_prompt"

# Valeurs par défaut des clés d'une brique. Une brique peut avoir été inscrite
# par une copie PLUS ANCIENNE du socle, qui ne connaît pas les clés ajoutées
# depuis : l'implémentation (la copie la plus récente) ne doit jamais lire une
# brique directement, seulement à travers _sorted_bricks, qui complète.
_BRICK_DEFAULTS: Final = {
    "title": "",
    "icon": "mdi:puzzle",
    "element": None,
    "module_url": None,
    "admin_only": True,
    "config_panel": False,  # 0.1.2
    "sections": [],
    "status_command": None,
    "api": None,
    "substack_url": None,
    "version": None,
    "documentation": None,
    "core_version": "0.0.0",
    "descriptor": {},  # 0.1.4 : descripteur brut, pour les clés à venir
    "complements": [],  # 0.2.0
}

_TEXTS: Final = {
    "fr": {
        "issue_title": "Regrouper vos intégrations SDR dans le Hub SDR",
        "issue_description": (
            "Vous avez maintenant plusieurs intégrations SDR : {bricks}.\n\n"
            "Elles peuvent partager **une seule entrée** du menu de gauche, nommée "
            "« Hub SDR ». Chaque intégration y garde sa propre page, et rien d'autre "
            "ne change : entités, réglages et notifications restent identiques.\n\n"
            "![Exemple : avant et après]({image})\n\n"
            "Les anciennes adresses des pages restent valables.\n\n"
            "Tant que vous ne validez pas, chaque intégration garde son entrée."
        ),
        "grouped_title": "Hub SDR activé",
        "grouped_message": (
            "Vos intégrations SDR sont regroupées sous l'entrée **Hub SDR** du menu "
            "de gauche : {bricks}.\n\n![Nouvelle entrée du menu]({image})\n\n"
            "Pour masquer l'entrée : Hub SDR → Réglages."
        ),
        "joined_title": "Hub SDR : nouvelle intégration",
        "joined_message": "**{brick}** a rejoint le Hub SDR, dans le menu de gauche.",
        "and": "et",
    },
    "en": {
        "issue_title": "Group your SDR integrations in the SDR Hub",
        "issue_description": (
            "You now have several SDR integrations: {bricks}.\n\n"
            "They can share **a single entry** in the left menu, named "
            "“Hub SDR”. Each integration keeps its own page, and nothing else "
            "changes: entities, settings and notifications stay the same.\n\n"
            "![Example: before and after]({image})\n\n"
            "Former page addresses keep working.\n\n"
            "Until you confirm, each integration keeps its own entry."
        ),
        "grouped_title": "SDR Hub enabled",
        "grouped_message": (
            "Your SDR integrations are now grouped under the **Hub SDR** entry "
            "of the left menu: {bricks}.\n\n![New menu entry]({image})\n\n"
            "To hide the entry: Hub SDR → Settings."
        ),
        "joined_title": "SDR Hub: new integration",
        "joined_message": "**{brick}** joined the SDR Hub, in the left menu.",
        "and": "and",
    },
}


# --------------------------------------------------------------------------
# Outils
# --------------------------------------------------------------------------


def _version_tuple(version: str) -> tuple[int, ...]:
    """« 0.10.2 » → (0, 10, 2) ; une partie illisible vaut 0."""
    parts: list[int] = []
    for part in str(version).split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


def _lang(hass: HomeAssistant) -> str:
    return "fr" if str(hass.config.language or "").lower().startswith("fr") else "en"


def _text(hass: HomeAssistant, key: str) -> str:
    return _TEXTS[_lang(hass)][key]


def _localized(value: Any, lang: str) -> str:
    """Accepte une chaîne ou un dict {"fr": …, "en": …}."""
    if isinstance(value, dict):
        return str(value.get(lang) or value.get("en") or next(iter(value.values()), ""))
    return str(value or "")


def _join_names(names: list[str], word_and: str) -> str:
    if len(names) <= 1:
        return "".join(names)
    return f"{', '.join(names[:-1])} {word_and} {names[-1]}"


def _hub(hass: HomeAssistant) -> dict[str, Any]:
    """État partagé entre toutes les copies du socle."""
    return hass.data.setdefault(
        DATA_KEY,
        {
            "schema": SCHEMA_VERSION,
            "bricks": {},  # domaine → descripteur (dict)
            "order": 0,  # compteur d'inscription (départage les égalités)
            "impl": None,  # implémentation de la copie la plus récente
            "panels": {},  # url → signature des panneaux posés par le hub
            "static": [],  # domaines dont les fichiers web sont servis
            "settings": None,  # réglages persistants (dict), None avant chargement
            "store": None,
            "store_task": None,
            "cancel_apply": None,
            "issue_domain": None,
        },
    )


def _owner(hub: dict[str, Any]) -> dict[str, Any] | None:
    """Brique dont le socle est le plus récent (à égalité : la première inscrite)."""
    bricks = list(hub["bricks"].values())
    if not bricks:
        return None
    return max(bricks, key=lambda b: (_version_tuple(b["core_version"]), -b["order"]))


def _sorted_bricks(hub: dict[str, Any]) -> list[dict[str, Any]]:
    """Briques dans l'ordre d'inscription, complétées des clés manquantes."""
    return [
        {**_BRICK_DEFAULTS, **brick}
        for brick in sorted(hub["bricks"].values(), key=lambda b: b["order"])
    ]


def _shell_url(domain: str) -> str:
    return f"{STATIC_PREFIX}/{domain}/hub-sdr-panel.js?v={HUB_CORE_VERSION}"


def _image_url(hub: dict[str, Any], lang: str) -> str:
    owner = _owner(hub)
    domain = owner["domain"] if owner else "_"
    return f"{STATIC_PREFIX}/{domain}/grouping_{lang}.svg"


# --------------------------------------------------------------------------
# Réglages persistants
# --------------------------------------------------------------------------


async def _async_load_settings(hass: HomeAssistant) -> None:
    hub = _hub(hass)
    if hub["settings"] is not None:
        return
    if hub["store_task"] is None:
        store: Store[dict[str, Any]] = Store(hass, STORE_VERSION, STORE_KEY)
        hub["store"] = store
        hub["store_task"] = hass.async_create_task(store.async_load())
    data = await hub["store_task"]
    if hub["settings"] is None:
        settings = dict(_DEFAULT_SETTINGS)
        if isinstance(data, dict):
            settings.update({k: v for k, v in data.items() if k in _DEFAULT_SETTINGS})
        settings["known"] = [str(d) for d in settings.get("known") or []]
        star = settings.get("star_prompt")
        settings["star_prompt"] = (
            {
                str(user): [str(d) for d in domains]
                for user, domains in star.items()
                if isinstance(domains, list)
            }
            if isinstance(star, dict)
            else {}
        )
        hub["settings"] = settings


async def _async_save_settings(hass: HomeAssistant) -> None:
    hub = _hub(hass)
    if hub["store"] is not None and hub["settings"] is not None:
        await hub["store"].async_save(dict(hub["settings"]))


# --------------------------------------------------------------------------
# API publique des briques
# --------------------------------------------------------------------------


async def async_register_brick(
    hass: HomeAssistant, entry: ConfigEntry, descriptor: dict[str, Any]
) -> None:
    """Inscrit la brique (à appeler dans async_setup_entry).

    Clés du descripteur (contrat hub_sdr_api v1) :
    - domain (obligatoire), title (chaîne ou {"fr", "en"}), icon ("mdi:…") ;
    - legacy_url : adresse de la page de la brique, sans « / » (ex. "partition-map") ;
    - element et module_url : élément web de la brique et son JavaScript ;
    - admin_only (bool), sections : [{"id", "title", "icon", "admin_only"}] ;
    - config_panel (bool, False par défaut) : la roue dentée de l'intégration,
      dans Paramètres, ouvre sa page au lieu des options. Home Assistant n'affiche
      alors PLUS l'options flow : réservé aux briques qui n'en ont pas ;
    - status_command (facultatif) : commande WebSocket qui renvoie
      {"state": "ok" | "todo" | "warning" | "error", "text": "…"} ;
    - api (ex. "partition_map_api v1"), substack_url (fiche de l'intégration) ;
    - complements (0.2.0) : [{"id", "section", "name", "description", "required",
      "domain", "repository" ("propriétaire/dépôt"), "url", "toggle_command",
      "settings"}] ; section, name et description en chaîne ou {"fr", "en"}.
    """
    domain = str(descriptor["domain"])
    hub = _hub(hass)
    await _async_load_settings(hass)

    # La copie la plus récente fournit l'implémentation.
    impl = hub["impl"]
    if impl is None or _version_tuple(HUB_CORE_VERSION) > _version_tuple(impl["core_version"]):
        hub["impl"] = _IMPL

    await _async_serve_static(hass, domain)
    websocket_api.async_register_command(hass, WS_BRICKS, _ws_bricks, _WS_BRICKS_SCHEMA)
    websocket_api.async_register_command(hass, WS_SETTINGS, _ws_settings, _WS_SETTINGS_SCHEMA)
    websocket_api.async_register_command(hass, WS_STAR, _ws_star, _WS_STAR_SCHEMA)

    brick = hub["bricks"].get(domain)
    if brick is None:
        hub["order"] += 1
        brick = {"order": hub["order"], "entries": []}
        hub["bricks"][domain] = brick
    brick.update(
        {
            "domain": domain,
            "title": descriptor.get("title") or domain,
            "icon": descriptor.get("icon") or "mdi:puzzle",
            "legacy_url": str(descriptor.get("legacy_url") or domain.replace("_", "-")).strip("/"),
            "element": descriptor.get("element"),
            "module_url": descriptor.get("module_url"),
            "admin_only": bool(descriptor.get("admin_only", True)),
            "config_panel": bool(descriptor.get("config_panel", False)),
            "sections": list(descriptor.get("sections") or []),
            "status_command": descriptor.get("status_command"),
            "api": descriptor.get("api"),
            "substack_url": descriptor.get("substack_url"),
            "version": descriptor.get("version") or _manifest_value(hass, domain, "version"),
            "documentation": _manifest_value(hass, domain, "documentation"),
            "core_version": HUB_CORE_VERSION,
            "shell_url": _shell_url(domain),
            "descriptor": dict(descriptor),
            "complements": [dict(c) for c in descriptor.get("complements") or [] if c.get("id")],
        }
    )
    if entry.entry_id not in brick["entries"]:
        brick["entries"].append(entry.entry_id)

    await hub["impl"]["on_register"](hass, domain)


async def async_unregister_brick(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Retire la brique (à appeler dans async_unload_entry).

    Une intégration à plusieurs entrées ne quitte le hub qu'au déchargement de
    sa dernière entrée.
    """
    hub = hass.data.get(DATA_KEY)
    if not hub:
        return
    brick = hub["bricks"].get(entry.domain)
    if brick is None:
        return
    if entry.entry_id in brick["entries"]:
        brick["entries"].remove(entry.entry_id)
    if brick["entries"]:
        return
    del hub["bricks"][entry.domain]
    if hub["impl"] is not None:
        hub["impl"]["schedule_apply"](hass)


async def async_remove_brick(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """À appeler dans async_remove_entry : la brique est désinstallée.

    Elle est oubliée : si elle revient plus tard, elle sera annoncée comme
    nouvelle.
    """
    hub = hass.data.get(DATA_KEY)
    if not hub or entry.domain in hub["bricks"]:
        return
    await _async_load_settings(hass)
    known = hub["settings"]["known"]
    if entry.domain in known:
        known.remove(entry.domain)
        await _async_save_settings(hass)


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow | None:
    """Flow de réparation du hub, ou None si l'issue ne vient pas du hub.

    Dans repairs.py de la brique :
        flow = await hub_sdr.async_create_fix_flow(hass, issue_id, data)
        if flow is not None:
            return flow
    """
    if not issue_id.startswith("hub_sdr_"):
        return None
    hub = hass.data.get(DATA_KEY) or {}
    impl = hub.get("impl") or _IMPL
    return impl["create_fix_flow"](hass, issue_id, data)


def _manifest_value(hass: HomeAssistant, domain: str, key: str) -> str | None:
    try:
        integration = async_get_loaded_integration(hass, domain)
    except IntegrationNotLoaded:
        return None
    value = getattr(integration, key, None)
    return str(value) if value else None


async def _async_serve_static(hass: HomeAssistant, domain: str) -> None:
    """Sert les fichiers web de CETTE copie sous /hub_sdr_static/<domaine>.

    Chaque brique sert sa propre copie à sa propre adresse : une adresse
    statique ne peut être enregistrée qu'une fois par démarrage de HA.
    """
    hub = _hub(hass)
    if domain in hub["static"] or getattr(hass, "http", None) is None:
        return
    from homeassistant.components.http import StaticPathConfig

    await hass.http.async_register_static_paths(
        [StaticPathConfig(f"{STATIC_PREFIX}/{domain}", str(_WWW), cache_headers=False)]
    )
    hub["static"].append(domain)


# --------------------------------------------------------------------------
# Implémentation (celle de la copie la plus récente est utilisée)
# --------------------------------------------------------------------------


async def _impl_on_register(hass: HomeAssistant, domain: str) -> None:
    hub = _hub(hass)
    settings = hub["settings"]
    if domain not in settings["known"]:
        settings["known"].append(domain)
        await _async_save_settings(hass)
        if settings["grouped"] and len(hub["bricks"]) >= 2:
            title = _localized(hub["bricks"][domain].get("title") or domain, _lang(hass))
            persistent_notification.async_create(
                hass,
                _text(hass, "joined_message").format(brick=title),
                _text(hass, "joined_title"),
                f"{NOTIF_JOINED}_{domain}",
            )
    _impl_schedule_apply(hass)


@callback
def _impl_schedule_apply(hass: HomeAssistant) -> None:
    hub = _hub(hass)
    if hub["cancel_apply"] is not None:
        hub["cancel_apply"]()

    @callback
    def _run(_now: Any) -> None:
        hub["cancel_apply"] = None
        current = hub["impl"] or _IMPL
        current["apply"](hass)

    hub["cancel_apply"] = async_call_later(
        hass, APPLY_DELAY, HassJob(_run, cancel_on_shutdown=True)
    )


def _is_grouped(hub: dict[str, Any]) -> bool:
    return len(hub["bricks"]) >= 2 and bool(hub["settings"] and hub["settings"]["grouped"])


@callback
def _impl_apply(hass: HomeAssistant) -> None:
    """Pose les panneaux, la réparation de regroupement, et retire le reste."""
    hub = _hub(hass)
    if hass.is_stopping or hub["settings"] is None:
        return
    lang = _lang(hass)
    owner = _owner(hub)
    grouped = _is_grouped(hub)
    desired: dict[str, dict[str, Any]] = {}

    if owner is not None:
        for brick in _sorted_bricks(hub):
            desired[brick["legacy_url"]] = {
                "sidebar_title": None if grouped else _localized(brick["title"], lang),
                "sidebar_icon": brick["icon"],
                "require_admin": brick["admin_only"],
                "config": {"brick": brick["domain"]},
                "config_panel_domain": brick["domain"] if brick["config_panel"] else None,
                "module_url": owner["shell_url"],
            }
        if grouped:
            show = bool(hub["settings"]["show_in_sidebar"])
            desired[HUB_URL] = {
                "sidebar_title": HUB_TITLE if show else None,
                "sidebar_icon": HUB_ICON,
                "require_admin": all(b["admin_only"] for b in _sorted_bricks(hub)),
                "config": {},
                "config_panel_domain": None,
                "module_url": owner["shell_url"],
            }

    panels: dict[str, Any] = hub["panels"]
    for url in [u for u in panels if u not in desired]:
        frontend.async_remove_panel(hass, url, warn_if_unknown=False)
        del panels[url]

    for url, kwargs in desired.items():
        signature = repr(sorted(kwargs.items()))
        if panels.get(url) == signature:
            continue
        config = dict(kwargs["config"])
        config["_panel_custom"] = {
            "name": PANEL_ELEMENT,
            "embed_iframe": False,
            "trust_external": False,
            "module_url": kwargs["module_url"],
        }
        try:
            frontend.async_register_built_in_panel(
                hass,
                component_name="custom",
                sidebar_title=kwargs["sidebar_title"],
                sidebar_icon=kwargs["sidebar_icon"],
                frontend_url_path=url,
                config=config,
                require_admin=kwargs["require_admin"],
                update=url in panels,
                config_panel_domain=kwargs["config_panel_domain"],
            )
        except ValueError:
            # INFO et non WARNING : consigne Bug Beacon (un WARNING devient une
            # réparation chez l'utilisateur) ; la brique reste accessible.
            _LOGGER.info(
                "Hub SDR : l'adresse /%s est déjà prise par un autre panneau ; "
                "la brique reste accessible depuis le hub",
                url,
            )
            continue
        panels[url] = signature

    _apply_grouping_issue(hass, hub, owner, lang)


def _apply_grouping_issue(
    hass: HomeAssistant, hub: dict[str, Any], owner: dict[str, Any] | None, lang: str
) -> None:
    wanted = owner is not None and len(hub["bricks"]) >= 2 and not hub["settings"]["grouped"]
    current = hub["issue_domain"]
    if current and (not wanted or current != owner["domain"]):
        ir.async_delete_issue(hass, current, ISSUE_GROUPING)
        hub["issue_domain"] = None
    if not wanted:
        return
    names = [_localized(b["title"], lang) for b in _sorted_bricks(hub)]
    ir.async_create_issue(
        hass,
        owner["domain"],
        ISSUE_GROUPING,
        is_fixable=True,
        is_persistent=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_GROUPING,
        translation_placeholders={
            "title": _text(hass, "issue_title"),
            "description": _text(hass, "issue_description").format(
                bricks=_join_names(names, _text(hass, "and")), image=_image_url(hub, lang)
            ),
        },
    )
    hub["issue_domain"] = owner["domain"]


async def _impl_accept_grouping(hass: HomeAssistant) -> None:
    """Validation de la réparation : regroupement, puis confirmation."""
    hub = _hub(hass)
    await _async_load_settings(hass)
    hub["settings"]["grouped"] = True
    await _async_save_settings(hass)
    if hub["issue_domain"]:
        ir.async_delete_issue(hass, hub["issue_domain"], ISSUE_GROUPING)
        hub["issue_domain"] = None
    (hub["impl"] or _IMPL)["apply"](hass)
    lang = _lang(hass)
    names = [_localized(b["title"], lang) for b in _sorted_bricks(hub)]
    persistent_notification.async_create(
        hass,
        _text(hass, "grouped_message").format(
            bricks=_join_names(names, _text(hass, "and")), image=_image_url(hub, lang)
        ),
        _text(hass, "grouped_title"),
        NOTIF_GROUPED,
    )


class _GroupingFlow(RepairsFlow):
    """Réparation « Regrouper vos intégrations SDR » : une seule confirmation."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is not None:
            hub = _hub(self.hass)
            await (hub["impl"] or _IMPL)["accept_grouping"](self.hass)
            return self.async_create_entry(data={})
        hub = _hub(self.hass)
        lang = _lang(self.hass)
        names = [_localized(b["title"], lang) for b in _sorted_bricks(hub)]
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={
                "title": _text(self.hass, "issue_title"),
                "description": _text(self.hass, "issue_description").format(
                    bricks=_join_names(names, _text(self.hass, "and")),
                    image=_image_url(hub, lang),
                ),
            },
        )


def _impl_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow | None:
    if issue_id == ISSUE_GROUPING:
        return _GroupingFlow()
    return None


def _admin_targets(hass: HomeAssistant, domain: str) -> list[str | None]:
    """Cibles « téléphone admin » publiées par une brique (lecture seule)."""
    registry = er.async_get(hass)
    targets: list[str | None] = []
    for entity in registry.entities.values():
        if entity.platform != domain or not entity.unique_id.endswith(ADMIN_TARGET_SUFFIX):
            continue
        state = hass.states.get(entity.entity_id)
        value = state.attributes.get(ATTR_NOTIFY_SERVICE) if state else None
        if value not in targets:
            targets.append(value)
    return targets


def _install_url(complement: dict[str, Any]) -> str | None:
    repository = str(complement.get("repository") or "").strip().strip("/")
    if repository.count("/") == 1 and all(repository.split("/")):
        owner, repo = repository.split("/")
        return INSTALL_URL.format(owner=owner, repo=repo)
    url = complement.get("url")
    return str(url) if url else None


def _integration_state(hass: HomeAssistant, complement: dict[str, Any]) -> str | None:
    """État d'une intégration complément, sans accès disque (appel synchrone).

    configured : au moins une entrée de configuration, ou chargée (YAML) ;
    not_configured : présente mais sans entrée ; missing : absente.
    Une intégration intégrée à HA (sans repository) n'est jamais « absente ».
    """
    domain = complement.get("domain")
    if not domain:
        return None
    if hass.config_entries.async_entries(domain) or domain in hass.config.components:
        return "configured"
    custom = hass.data.get(DATA_CUSTOM_COMPONENTS)
    if isinstance(custom, dict) and domain in custom:
        return "not_configured"
    return "missing" if complement.get("repository") else "not_configured"


def _complement_view(
    hass: HomeAssistant,
    hub: dict[str, Any],
    brick: dict[str, Any],
    complement: dict[str, Any],
    lang: str,
) -> dict[str, Any]:
    domain = complement.get("domain")
    return {
        "id": str(complement.get("id")),
        "section": _localized(complement.get("section"), lang),
        "name": _localized(complement.get("name") or complement.get("id"), lang),
        "description": _localized(complement.get("description"), lang),
        "required": bool(complement.get("required")),
        "domain": domain,
        "state": _integration_state(hass, complement),
        "install_url": _install_url(complement),
        "url": complement.get("url"),
        # Complément qui est lui-même une brique du hub : lien « Ouvrir ».
        "brick": domain if domain in hub["bricks"] and domain != brick["domain"] else None,
        "toggle_command": complement.get("toggle_command"),
        "settings": bool(complement.get("settings")),
    }


def _star_prompt(
    hass: HomeAssistant, hub: dict[str, Any], brick: dict[str, Any], user_id: str | None
) -> dict[str, str] | None:
    """Invitation « étoile sur GitHub » pour cette brique et cet administrateur, ou None."""
    if not user_id:
        return None
    url = str(brick.get("documentation") or "")
    if not url.startswith("https://github.com/"):
        return None
    answered = (hub["settings"] or {}).get("star_prompt", {}).get(user_id, [])
    if brick["domain"] in answered:
        return None
    entries = hass.config_entries.async_entries(brick["domain"])
    created = [e.created_at for e in entries if getattr(e, "created_at", None)]
    if not created or dt_util.utcnow() - min(created) < STAR_DELAY:
        return None
    return {"url": url}


def _impl_payload(
    hass: HomeAssistant, is_admin: bool, user_id: str | None = None
) -> dict[str, Any]:
    hub = _hub(hass)
    lang = _lang(hass)
    owner = _owner(hub)
    settings = hub["settings"] or _DEFAULT_SETTINGS
    bricks = []
    for brick in _sorted_bricks(hub):
        if brick["admin_only"] and not is_admin:
            continue
        item = {
            key: brick.get(key)
            for key in (
                "domain",
                "icon",
                "legacy_url",
                "element",
                "module_url",
                "admin_only",
                "status_command",
                "api",
                "substack_url",
                "version",
                "documentation",
                "core_version",
            )
        }
        item["title"] = _localized(brick["title"], lang)
        item["sections"] = [
            {
                "id": str(section.get("id")),
                "title": _localized(section.get("title"), lang),
                "icon": section.get("icon"),
            }
            for section in brick["sections"]
            if is_admin or not section.get("admin_only")
        ]
        item["complements"] = [
            _complement_view(hass, hub, brick, complement, lang)
            for complement in brick["complements"]
        ]
        if is_admin:
            item["admin_targets"] = _admin_targets(hass, brick["domain"])
        item["star_prompt"] = _star_prompt(hass, hub, brick, user_id) if is_admin else None
        bricks.append(item)
    return {
        "schema": SCHEMA_VERSION,
        # Application Companion (0.3.0) : téléphones reliés, pour les Réglages.
        "companion": (
            {"devices": len(hass.config_entries.async_entries("mobile_app"))} if is_admin else None
        ),
        "core_version": owner["core_version"] if owner else HUB_CORE_VERSION,
        "grouped": _is_grouped(hub),
        "is_admin": is_admin,
        "lang": lang,
        "hub": {
            "title": HUB_TITLE,
            "url": HUB_URL,
            "substack_url": SUBSTACK_URL,
            "github_url": GITHUB_URL,
            "site_url": SITE_URL,
            # Page statique de redirection vers les stores (QR code des Réglages).
            "companion_url": (
                f"{STATIC_PREFIX}/{owner['domain']}/companion.html" if owner else None
            ),
        },
        "settings": {"show_in_sidebar": bool(settings["show_in_sidebar"])},
        "bricks": bricks,
    }


async def _impl_set_settings(hass: HomeAssistant, changes: dict[str, Any]) -> None:
    hub = _hub(hass)
    await _async_load_settings(hass)
    if "show_in_sidebar" in changes:
        hub["settings"]["show_in_sidebar"] = bool(changes["show_in_sidebar"])
    await _async_save_settings(hass)
    (hub["impl"] or _IMPL)["apply"](hass)


async def _impl_answer_star(hass: HomeAssistant, user_id: str, domain: str) -> None:
    """Retient la réponse (l'un ou l'autre bouton) de cet utilisateur pour cette brique."""
    hub = _hub(hass)
    await _async_load_settings(hass)
    answered = hub["settings"]["star_prompt"].setdefault(user_id, [])
    if domain not in answered:
        answered.append(domain)
        await _async_save_settings(hass)


_IMPL: Final[dict[str, Any]] = {
    "core_version": HUB_CORE_VERSION,
    "on_register": _impl_on_register,
    "schedule_apply": _impl_schedule_apply,
    "apply": _impl_apply,
    "accept_grouping": _impl_accept_grouping,
    "create_fix_flow": _impl_create_fix_flow,
    "payload": _impl_payload,
    "set_settings": _impl_set_settings,
    "answer_star": _impl_answer_star,
}


# --------------------------------------------------------------------------
# WebSocket : enregistré par chaque copie, délègue toujours à l'implémentation
# --------------------------------------------------------------------------

_WS_BRICKS_SCHEMA: Final = websocket_api.BASE_COMMAND_MESSAGE_SCHEMA.extend(
    {vol.Required("type"): WS_BRICKS}
)
_WS_SETTINGS_SCHEMA: Final = websocket_api.BASE_COMMAND_MESSAGE_SCHEMA.extend(
    {vol.Required("type"): WS_SETTINGS, vol.Optional("show_in_sidebar"): bool}
)


_WS_STAR_SCHEMA: Final = websocket_api.BASE_COMMAND_MESSAGE_SCHEMA.extend(
    {
        vol.Required("type"): WS_STAR,
        vol.Required("domain"): str,
        vol.Required("answer"): vol.In(["star", "dismiss"]),
    }
)


def _payload_for(hass: HomeAssistant, impl: dict[str, Any], user: Any) -> dict[str, Any]:
    is_admin = bool(user.is_admin)
    if _version_tuple(impl["core_version"]) >= (0, 3, 3):
        return impl["payload"](hass, is_admin, user.id)
    return impl["payload"](hass, is_admin)


@callback
def _ws_bricks(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    impl = _hub(hass)["impl"] or _IMPL
    connection.send_result(msg["id"], _payload_for(hass, impl, connection.user))


@websocket_api.async_response
async def _ws_star(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    if not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Réservé aux administrateurs")
        return
    impl = _hub(hass)["impl"] or _IMPL
    answer = impl.get("answer_star", _impl_answer_star)
    await answer(hass, connection.user.id, str(msg["domain"]))
    connection.send_result(msg["id"], {"answered": True})


@websocket_api.async_response
async def _ws_settings(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    if not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Réservé aux administrateurs")
        return
    impl = _hub(hass)["impl"] or _IMPL
    changes = {k: v for k, v in msg.items() if k not in ("id", "type")}
    await impl["set_settings"](hass, changes)
    connection.send_result(msg["id"], _payload_for(hass, impl, connection.user))


__all__: Final[list[str]] = [
    "HUB_CORE_VERSION",
    "async_create_fix_flow",
    "async_register_brick",
    "async_remove_brick",
    "async_unregister_brick",
]
