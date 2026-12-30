/*
 * Hub SDR : coquille du panneau latéral unifié des intégrations SDR.
 *
 * HUB_CORE_VERSION = "0.3.3"
 *
 * Copié À L'IDENTIQUE dans chaque intégration (custom_components/<domaine>/hub_sdr/www/).
 * Sans dépendance. Les données ne passent jamais par innerHTML : tout le texte
 * est posé avec textContent.
 *
 * Deux modes :
 * - hub (/hub-sdr) : vue d'ensemble, réglages, à propos, puis une rubrique par brique ;
 * - brique (adresse propre de la brique, config.brick) : la brique seule.
 *
 * Contrat d'une brique (sdr_hub_api v1) : un élément web, chargé depuis
 * module_url à la première ouverture, qui reçoit hass, narrow, section et hub
 * ({ navigate(path), coreVersion, lang, embedded: true }). En mode intégré, la
 * brique ne dessine ni barre de titre ni bouton de menu.
 */

const HUB_CORE_VERSION = "0.3.3";
const ELEMENT_NAME = "hub-sdr-panel";

const TXT = {
  fr: {
    home: "Accueil",
    overview: "Vue d'ensemble",
    settings: "Réglages",
    about: "À propos",
    overviewTitle: "Vos intégrations SDR",
    overviewSub: "Chaque intégration garde sa page ; le hub les rassemble au même endroit.",
    noBrick: "Aucune intégration SDR n'est chargée.",
    version: "Version",
    open: "Ouvrir",
    settingsTitle: "Réglages du Hub SDR",
    settingsSub: "Préférences communes aux intégrations SDR.",
    menuCard: "Menu de Home Assistant",
    menuLabel: "Afficher « Hub SDR » dans le menu de gauche",
    menuHelp:
      "Masqué, le hub reste ouvert à son adresse, /hub-sdr : à garder en favori ou dans un tableau de bord.",
    menuSolo: "Ce réglage s'applique quand au moins deux intégrations SDR sont regroupées.",
    phoneCard: "Téléphone et notifications",
    companionTitle: "Application Companion",
    companionInstalled: "Installée : {n} téléphone(s) relié(s) à Home Assistant.",
    companionMissing:
      "Aucun téléphone n'est relié. L'application Companion permet de recevoir les notifications des intégrations SDR. Scannez ce code avec le téléphone : il ouvre le bon store.",
    companionNetwork: "Le téléphone doit pouvoir joindre cette adresse de Home Assistant (même Wi-Fi, par exemple).",
    companionLinks: "Ou directement :",
    adminTitle: "Téléphone admin de chaque intégration",
    phoneHelp:
      "Choisissez-le dans les options de chaque intégration : il peut être différent d'une intégration à l'autre.",
    phoneNone: "non défini",
    phoneEdit: "Modifier",
    phoneNoEntity: "pas de téléphone admin",
    aboutTitle: "À propos",
    aboutSub: "Système Domotique Résilient",
    aboutBrickTitle: "À propos de {name}",
    aboutBrickSub: "Une intégration du Système Domotique Résilient.",
    aboutDetails: "Détails",
    aboutHub: "À propos du Hub SDR",
    aboutHubSub: "Versions de toutes les intégrations SDR installées.",
    integrations: "Intégrations",
    github: "Le GitHub SDR",
    githubSub: "Code source de toutes les intégrations SDR.",
    complements: "Compléments",
    complementsTitle: "Compléments de {name}",
    complementsSub: "Ce qui va avec {name} : intégrations utiles et options.",
    required: "Requis",
    install: "Installer",
    add: "Ajouter",
    installedLabel: "Installé",
    openLabel: "Ouvrir",
    settingsLabel: "Régler",
    toggleError: "Le réglage n'a pas pu être changé.",
    versions: "Versions",
    core: "Socle commun",
    links: "Liens",
    site: "Le site SDR",
    siteSub: "Présentation de SDR et pages des intégrations.",
    substack: "Le Substack SDR",
    substackSub: "Articles et fiches des intégrations.",
    sheet: "Fiche de l'intégration",
    project: "Code source",
    issues: "Signaler un problème",
    reloadBanner: "Une nouvelle version est installée. Rechargez la page pour l'utiliser.",
    reloadButton: "Recharger la page",
    starText: "Si {title} vous rend service, une étoile sur GitHub aide d'autres personnes à la découvrir.",
    starButton: "Mettre une étoile sur GitHub",
    starNo: "Non merci",
    loadError: "Impossible de charger la page de cette intégration.",
    noPage: "Cette intégration n'a pas de page.",
    unknownBrick: "Intégration introuvable ou réservée aux administrateurs.",
    error: "Le Hub SDR ne répond pas.",
  },
  en: {
    home: "Home",
    overview: "Overview",
    settings: "Settings",
    about: "About",
    overviewTitle: "Your SDR integrations",
    overviewSub: "Each integration keeps its page; the hub gathers them in one place.",
    noBrick: "No SDR integration is loaded.",
    version: "Version",
    open: "Open",
    settingsTitle: "SDR Hub settings",
    settingsSub: "Preferences shared by the SDR integrations.",
    menuCard: "Home Assistant menu",
    menuLabel: "Show “Hub SDR” in the left menu",
    menuHelp:
      "When hidden, the hub still opens at its address, /hub-sdr: keep it as a bookmark or in a dashboard.",
    menuSolo: "This setting applies once at least two SDR integrations are grouped.",
    phoneCard: "Phone and notifications",
    companionTitle: "Companion app",
    companionInstalled: "Installed: {n} phone(s) linked to Home Assistant.",
    companionMissing:
      "No phone is linked. The Companion app lets you receive notifications from SDR integrations. Scan this code with the phone: it opens the right store.",
    companionNetwork: "The phone must be able to reach this Home Assistant address (same Wi-Fi, for example).",
    companionLinks: "Or directly:",
    adminTitle: "Admin phone of each integration",
    phoneHelp:
      "Choose it in the options of each integration: it may differ from one integration to another.",
    phoneNone: "not set",
    phoneEdit: "Edit",
    phoneNoEntity: "no admin phone",
    aboutTitle: "About",
    aboutSub: "Système Domotique Résilient",
    aboutBrickTitle: "About {name}",
    aboutBrickSub: "An integration of the Système Domotique Résilient.",
    aboutDetails: "Details",
    aboutHub: "About the SDR Hub",
    aboutHubSub: "Versions of all installed SDR integrations.",
    integrations: "Integrations",
    github: "The SDR GitHub",
    githubSub: "Source code of all SDR integrations.",
    complements: "Add-ons",
    complementsTitle: "Add-ons for {name}",
    complementsSub: "What goes with {name}: useful integrations and options.",
    required: "Required",
    install: "Install",
    add: "Add",
    installedLabel: "Installed",
    openLabel: "Open",
    settingsLabel: "Set up",
    toggleError: "The setting could not be changed.",
    versions: "Versions",
    core: "Shared core",
    links: "Links",
    site: "The SDR website",
    siteSub: "About SDR and the integration pages.",
    substack: "The SDR Substack",
    substackSub: "Articles and integration sheets.",
    sheet: "Integration sheet",
    project: "Source code",
    issues: "Report an issue",
    reloadBanner: "A new version is installed. Reload the page to use it.",
    reloadButton: "Reload the page",
    starText: "If {title} is useful to you, a star on GitHub helps other people find it.",
    starButton: "Star on GitHub",
    starNo: "No thanks",
    loadError: "Unable to load this integration page.",
    noPage: "This integration has no page.",
    unknownBrick: "Integration not found or reserved for administrators.",
    error: "The SDR Hub does not respond.",
  },
};

const STATE_COLORS = {
  ok: "var(--success-color, #43a047)",
  todo: "var(--warning-color, #ffa600)",
  warning: "var(--warning-color, #ffa600)",
  error: "var(--error-color, #db4437)",
};

const CSS = `
:host { display: block; height: 100%; background: var(--primary-background-color); color: var(--primary-text-color);
  font-family: var(--paper-font-body1_-_font-family, var(--ha-font-family-body, Roboto, sans-serif)); }
.root { height: 100vh; height: 100dvh; display: flex; flex-direction: column; }
.toolbar { flex: none; display: flex; align-items: center; gap: 8px; height: var(--header-height, 56px); padding: 0 12px;
  box-sizing: border-box; border-bottom: 1px solid var(--divider-color); background: var(--app-header-background-color, var(--primary-background-color));
  color: var(--app-header-text-color, var(--primary-text-color)); }
.toolbar .title { font-size: 20px; font-weight: 400; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.layout { display: flex; flex: 1; min-height: 0; }
nav { width: 240px; flex: none; overflow-y: auto; padding: 12px 8px; box-sizing: border-box; border-right: 1px solid var(--divider-color); }
nav .group { font-size: 11px; font-weight: 500; letter-spacing: .08em; text-transform: uppercase; color: var(--secondary-text-color);
  padding: 16px 12px 6px; }
nav .group:first-child { padding-top: 4px; }
nav a { display: flex; align-items: center; gap: 12px; padding: 0 12px; height: 40px; border-radius: 20px; color: var(--primary-text-color);
  text-decoration: none; font-size: 14px; cursor: pointer; }
nav a:hover { background: var(--secondary-background-color); }
nav a.active { background: rgba(var(--rgb-primary-color, 3, 169, 244), .12); color: var(--primary-color); font-weight: 500; }
nav a ha-icon { --mdc-icon-size: 20px; color: var(--secondary-text-color); }
nav a.active ha-icon { color: var(--primary-color); }
.narrow .layout { flex-direction: column; }
.narrow nav { width: auto; display: flex; gap: 4px; overflow-x: auto; border-right: none; border-bottom: 1px solid var(--divider-color); padding: 8px; flex: none; }
.narrow nav .group { display: none; }
.narrow nav a { flex: none; height: 36px; }
main { flex: 1; overflow-y: auto; min-width: 0; }
.page { max-width: 920px; margin: 0 auto; padding: 24px 16px 48px; box-sizing: border-box; }
.brick-host { height: 100%; }
.brick-wrap { display: flex; flex-direction: column; height: 100%; }
.brick-wrap > .brick-host { flex: 1; min-height: 0; }
.star { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin: 12px 16px 0; padding: 12px 16px; border: 1px solid var(--divider-color); border-radius: 12px; background: var(--card-background-color); color: var(--primary-text-color); font-size: 14px; }
.star > ha-icon { color: var(--primary-color); flex: none; }
.star .star-text { flex: 1 1 240px; }
.star .star-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.star button { font: inherit; text-align: left; padding: 6px 14px; border-radius: 8px; cursor: pointer; background: transparent; color: var(--primary-text-color); border: 1px solid transparent; display: inline-flex; align-items: center; gap: 6px; }
.star button.star-yes { border-color: var(--divider-color); }
.star button:hover { background: var(--secondary-background-color); }
.star button ha-icon { --mdc-icon-size: 18px; }
h1 { font-size: 24px; font-weight: 400; margin: 0 0 4px; }
.sub { color: var(--secondary-text-color); margin: 0 0 24px; font-size: 14px; }
.card { background: var(--card-background-color); border-radius: var(--ha-card-border-radius, 12px);
  border: 1px solid var(--divider-color); padding: 16px; margin-bottom: 16px; box-shadow: var(--ha-card-box-shadow, none); }
.card h2 { font-size: 16px; font-weight: 500; margin: 0 0 12px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
.brick-card { cursor: pointer; display: flex; flex-direction: column; gap: 8px; margin: 0; }
.brick-card:hover { border-color: var(--primary-color); }
.brick-card .head { display: flex; align-items: center; gap: 12px; }
.brick-card .head ha-icon { color: var(--primary-color); }
.brick-card .name { font-size: 16px; font-weight: 500; }
.brick-card .status { display: flex; align-items: center; gap: 8px; font-size: 14px; color: var(--secondary-text-color); min-height: 20px; }
.dot { width: 8px; height: 8px; border-radius: 50%; flex: none; }
.brick-card .version { font-size: 12px; color: var(--secondary-text-color); margin-top: auto; }
.row { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 10px 0; border-top: 1px solid var(--divider-color); font-size: 14px; }
.row:first-of-type { border-top: none; }
.row .label { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.row .hint { color: var(--secondary-text-color); font-size: 12px; }
.row .value { color: var(--secondary-text-color); text-align: right; word-break: break-all; }
.row.clickable { cursor: pointer; }
.row.clickable:hover .label > span:first-child { color: var(--primary-color); }
.row .end { display: flex; align-items: center; gap: 4px; color: var(--secondary-text-color); }
.row .end ha-icon { --mdc-icon-size: 18px; }
.section-title { font-size: 12px; font-weight: 500; letter-spacing: .06em; text-transform: uppercase;
  color: var(--secondary-text-color); margin: 0 0 4px; }
.tag { font-size: 11px; font-weight: 500; padding: 1px 8px; border-radius: 10px; margin-left: 8px;
  background: rgba(var(--rgb-warning-color, 255, 166, 0), .18); color: var(--primary-text-color); vertical-align: 1px; }
.btn { font: inherit; font-size: 14px; border: 1px solid var(--divider-color); background: transparent;
  color: var(--primary-color); border-radius: 18px; padding: 6px 14px; cursor: pointer; white-space: nowrap; text-decoration: none; }
.btn:hover { background: var(--secondary-background-color); }
.ok-label { display: flex; align-items: center; gap: 4px; color: var(--success-color, #43a047); font-size: 14px; white-space: nowrap; }
.actions { display: flex; align-items: center; gap: 8px; flex: none; }
.subtitle { font-size: 14px; font-weight: 500; margin: 16px 0 4px; }
.companion { display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap; margin: 8px 0 4px; }
.qr { background: #fff; padding: 8px; border-radius: 8px; border: 1px solid var(--divider-color); line-height: 0; }
.qr svg { width: 168px; height: 168px; display: block; }
.store-links { display: flex; flex-direction: column; gap: 6px; font-size: 14px; }
.help { color: var(--secondary-text-color); font-size: 13px; margin: 0 0 8px; }
a.link { color: var(--primary-color); text-decoration: none; }
a.link:hover { text-decoration: underline; }
label.switch { display: flex; align-items: center; gap: 12px; cursor: pointer; font-size: 14px; }
label.switch input { width: 18px; height: 18px; accent-color: var(--primary-color); }
.banner { margin: 12px 16px 0; padding: 12px 16px; border-radius: 8px; background: var(--warning-color, #ffa600); color: #000; font-size: 14px; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.banner-button { font: inherit; font-weight: 500; padding: 6px 14px; border-radius: 6px; border: 1px solid #000; background: transparent; color: #000; cursor: pointer; }
.banner-button:hover { background: rgba(0, 0, 0, 0.08); }
.empty { color: var(--secondary-text-color); padding: 24px 0; }
`;

function h(tag, attrs, children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === undefined || value === null || value === false) continue;
    if (key === "text") el.textContent = String(value);
    else if (key === "class") el.className = value;
    else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key in el && typeof value !== "string") el[key] = value;
    else el.setAttribute(key, value === true ? "" : String(value));
  }
  for (const child of [].concat(children || [])) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

function safeUrl(url) {
  if (typeof url !== "string") return null;
  return /^(https?:\/\/|\/)/.test(url) && !url.startsWith("//") ? url : null;
}

// Adresse lisible : hôte et chemin, sans « https:// » ni « / » final.
function displayUrl(href) {
  const url = new URL(href, location.href);
  return `${url.hostname}${url.pathname.replace(/\/$/, "")}`;
}

// Interrupteur de Home Assistant s'il est disponible, sinon une case à cocher.
function makeSwitch(label) {
  const el = customElements.get("ha-switch") ? document.createElement("ha-switch") : h("input", { type: "checkbox" });
  el.setAttribute("aria-label", label);
  return el;
}

class HubSdrPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null;
    this._error = false;
    this._statuses = {};
    this._loaded = {}; // domaine → version du JavaScript chargé
    this._elements = {}; // domaine → élément de la brique
    this._outdated = false;
    this._started = false;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._start();
    for (const el of Object.values(this._elements)) el.hass = hass;
    if (this._menuButton) this._menuButton.hass = hass;
  }

  set narrow(narrow) {
    const changed = this._narrow !== narrow;
    this._narrow = narrow;
    if (this._menuButton) this._menuButton.narrow = narrow;
    for (const el of Object.values(this._elements)) el.narrow = narrow;
    if (changed && this._started) this._render();
  }

  set route(route) {
    this._route = route;
    if (this._started) this._render();
  }

  set panel(panel) {
    this._panel = panel;
  }

  get _lang() {
    const lang = (this._hass && (this._hass.locale?.language || this._hass.language)) || "en";
    return String(lang).toLowerCase().startsWith("fr") ? "fr" : "en";
  }

  get _t() {
    return TXT[this._lang];
  }

  get _focus() {
    return this._panel?.config?.brick || null;
  }

  get _path() {
    return (this._route?.path || "").replace(/^\/+|\/+$/g, "");
  }

  get _prefix() {
    return this._route?.prefix || (this._focus ? "" : "/hub-sdr");
  }

  _navigate(path) {
    const target = path.startsWith("/") ? path : `${this._prefix}/${path}`;
    history.pushState(null, "", target);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }

  async _start() {
    this._started = true;
    await this._fetch();
    this._unsubReady = () => {};
    try {
      const handler = () => this._fetch();
      this._hass.connection.addEventListener("ready", handler);
      this._unsubReady = () => this._hass.connection.removeEventListener("ready", handler);
    } catch (_err) {
      /* connexion sans événements : rien à faire */
    }
  }

  disconnectedCallback() {
    if (this._unsubReady) this._unsubReady();
  }

  connectedCallback() {
    if (this._started) this._fetch();
  }

  async _fetch() {
    try {
      this._data = await this._hass.connection.sendMessagePromise({ type: "hub_sdr/bricks" });
      this._error = false;
    } catch (_err) {
      this._error = true;
    }
    this._checkVersions();
    this._render();
    this._fetchStatuses();
  }

  _checkVersions() {
    if (!this._data) return;
    // Jamais de rechargement automatique (revue du catalogue, 2026-12-18) : on signale
    // seulement, et c'est l'utilisateur qui recharge avec le bouton du bandeau.
    if (this._data.core_version !== HUB_CORE_VERSION) {
      this._outdated = true;
      return;
    }
    for (const brick of this._data.bricks) {
      const loaded = this._loaded[brick.domain];
      if (loaded && loaded !== brick.version) this._outdated = true;
    }
  }

  async _fetchStatuses() {
    if (!this._data) return;
    await Promise.all(
      this._data.bricks
        .filter((b) => b.status_command)
        .map(async (brick) => {
          try {
            this._statuses[brick.domain] = await this._hass.connection.sendMessagePromise({
              type: brick.status_command,
            });
          } catch (_err) {
            delete this._statuses[brick.domain];
          }
        })
    );
    if (this._page === "overview") this._render();
  }

  _brick(domain) {
    return this._data?.bricks.find((b) => b.domain === domain) || null;
  }

  // Analyse de l'adresse : { page, brick, section }.
  _parse() {
    const parts = this._path ? this._path.split("/") : [];
    if (this._focus) {
      if (parts[0] === "about") return { page: "brick-about", brick: this._focus };
      if (parts[0] === "complements") return { page: "brick-complements", brick: this._focus };
      return { page: "brick", brick: this._focus, section: parts[0] || null };
    }
    if (!parts.length) return { page: "overview" };
    if (parts[0] === "settings" || parts[0] === "about") return { page: parts[0] };
    if (parts[1] === "about") return { page: "brick-about", brick: parts[0] };
    if (parts[1] === "complements") return { page: "brick-complements", brick: parts[0] };
    return { page: "brick", brick: parts[0], section: parts[1] || null };
  }

  _render() {
    if (!this._hass) return;
    const t = this._t;
    const route = this._parse();
    this._page = route.page;
    const root = this.shadowRoot;
    root.textContent = "";
    root.append(h("style", { text: CSS }));
    const wrapper = h("div", { class: this._narrow ? "root narrow" : "root" });
    root.append(wrapper);

    const focusBrick = this._focus ? this._brick(this._focus) : null;
    const title = this._focus ? focusBrick?.title || "" : this._data?.hub?.title || "Hub SDR";
    this._menuButton = document.createElement("ha-menu-button");
    this._menuButton.hass = this._hass;
    this._menuButton.narrow = this._narrow;
    wrapper.append(h("div", { class: "toolbar" }, [this._menuButton, h("div", { class: "title", text: title })]));
    if (this._outdated) {
      wrapper.append(
        h("div", { class: "banner", role: "status" }, [
          h("span", { text: t.reloadBanner }),
          h("button", { class: "banner-button", type: "button", text: t.reloadButton, onclick: () => window.location.reload() }),
        ])
      );
    }

    const layout = h("div", { class: "layout" });
    wrapper.append(layout);

    if (this._error || !this._data) {
      layout.append(h("main", {}, h("div", { class: "page" }, h("p", { class: "empty", text: this._error ? t.error : "…" }))));
      return;
    }

    const nav = this._buildNav(route);
    if (nav) layout.append(nav);
    const main = h("main");
    layout.append(main);

    if (route.page === "overview") main.append(this._overview());
    else if (route.page === "settings") main.append(this._settings());
    else if (route.page === "about") main.append(this._about(null));
    else if (route.page === "brick-about") main.append(this._brickAbout(route.brick));
    else if (route.page === "brick-complements") main.append(this._complements(route.brick));
    else main.append(this._brickPage(route.brick, route.section));
  }

  _navLink(icon, label, path, active) {
    return h(
      "a",
      {
        class: active ? "active" : "",
        href: path.startsWith("/") ? path : `${this._prefix}/${path}`.replace(/\/$/, ""),
        onclick: (ev) => {
          if (ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button !== 0) return;
          ev.preventDefault();
          this._navigate(path);
        },
      },
      [h("ha-icon", { icon }), h("span", { text: label })]
    );
  }

  _buildNav(route) {
    const t = this._t;
    if (this._focus) {
      const brick = this._brick(this._focus);
      if (!brick) return null;
      const items = [];
      const sections = brick.sections || [];
      const current = route.section || sections[0]?.id || null;
      if (sections.length > 1) {
        for (const section of sections) {
          items.push(
            this._navLink(section.icon || brick.icon, section.title, section.id, route.page === "brick" && current === section.id)
          );
        }
      } else {
        items.push(this._navLink(brick.icon, brick.title, `${this._prefix}`, route.page === "brick"));
      }
      if (brick.complements?.length) {
        items.push(this._navLink("mdi:puzzle-plus-outline", t.complements, "complements", route.page === "brick-complements"));
      }
      items.push(this._navLink("mdi:information-outline", t.about, "about", route.page === "brick-about"));
      return h("nav", {}, items);
    }
    const items = [h("div", { class: "group", text: t.home })];
    items.push(this._navLink("mdi:view-dashboard-outline", t.overview, `${this._prefix}`, route.page === "overview"));
    if (this._data.is_admin) items.push(this._navLink("mdi:tune-variant", t.settings, "settings", route.page === "settings"));
    items.push(this._navLink("mdi:information-outline", t.about, "about", route.page === "about"));
    for (const brick of this._data.bricks) {
      items.push(h("div", { class: "group", text: brick.title }));
      const sections = brick.sections || [];
      if (!sections.length) {
        items.push(this._navLink(brick.icon, brick.title, brick.domain, route.page === "brick" && route.brick === brick.domain));
      } else {
        const current = route.brick === brick.domain ? route.section || sections[0].id : null;
        for (const section of sections) {
          items.push(
            this._navLink(
              section.icon || brick.icon,
              section.title,
              `${brick.domain}/${section.id}`,
              route.page === "brick" && route.brick === brick.domain && current === section.id
            )
          );
        }
      }
      if (brick.complements?.length) {
        items.push(
          this._navLink(
            "mdi:puzzle-plus-outline",
            t.complements,
            `${brick.domain}/complements`,
            route.page === "brick-complements" && route.brick === brick.domain
          )
        );
      }
      items.push(
        this._navLink(
          "mdi:information-outline",
          t.about,
          `${brick.domain}/about`,
          route.page === "brick-about" && route.brick === brick.domain
        )
      );
    }
    return h("nav", {}, items);
  }

  _overview() {
    const t = this._t;
    const page = h("div", { class: "page" }, [h("h1", { text: t.overviewTitle }), h("p", { class: "sub", text: t.overviewSub })]);
    if (!this._data.bricks.length) {
      page.append(h("p", { class: "empty", text: t.noBrick }));
      return page;
    }
    const grid = h("div", { class: "grid" });
    for (const brick of this._data.bricks) {
      const status = this._statuses[brick.domain];
      const color = status ? STATE_COLORS[status.state] || "var(--disabled-text-color)" : null;
      grid.append(
        h("div", { class: "card brick-card", onclick: () => this._navigate(brick.domain) }, [
          h("div", { class: "head" }, [h("ha-icon", { icon: brick.icon }), h("div", { class: "name", text: brick.title })]),
          h(
            "div",
            { class: "status" },
            status ? [h("span", { class: "dot", style: `background:${color}` }), h("span", { text: status.text || "" })] : []
          ),
          h("div", { class: "version", text: brick.version ? `${t.version} ${brick.version}` : "" }),
        ])
      );
    }
    page.append(grid);
    return page;
  }

  _settings() {
    const t = this._t;
    const data = this._data;
    const page = h("div", { class: "page" }, [h("h1", { text: t.settingsTitle }), h("p", { class: "sub", text: t.settingsSub })]);
    const checkbox = h("input", {
      type: "checkbox",
      checked: !!data.settings.show_in_sidebar,
      disabled: !data.grouped,
      onchange: async (ev) => {
        ev.target.disabled = true;
        try {
          this._data = await this._hass.connection.sendMessagePromise({
            type: "hub_sdr/settings",
            show_in_sidebar: ev.target.checked,
          });
        } catch (_err) {
          ev.target.checked = !ev.target.checked;
        }
        this._render();
      },
    });
    page.append(
      h("div", { class: "card" }, [
        h("h2", { text: t.menuCard }),
        h("label", { class: "switch" }, [checkbox, h("span", { text: t.menuLabel })]),
        h("p", { class: "help", style: "margin-top:8px", text: data.grouped ? t.menuHelp : t.menuSolo }),
      ])
    );
    const phones = h("div", { class: "card" }, [h("h2", { text: t.phoneCard }), h("p", { class: "subtitle", text: t.companionTitle })]);
    phones.append(this._companion());
    phones.append(h("p", { class: "subtitle", text: t.adminTitle }), h("p", { class: "help", text: t.phoneHelp }));
    for (const brick of data.bricks) {
      const targets = brick.admin_targets || [];
      const value = targets.length ? targets.map((v) => v || t.phoneNone).join(", ") : t.phoneNoEntity;
      phones.append(
        h("div", { class: "row" }, [
          h("div", { class: "label" }, [h("span", { text: brick.title }), h("span", { class: "hint", text: value })]),
          h("a", {
            class: "link",
            href: `/config/integrations/integration/${encodeURIComponent(brick.domain)}`,
            text: t.phoneEdit,
          }),
        ])
      );
    }
    page.append(phones);
    return page;
  }

  _link(label, hint, url) {
    const href = safeUrl(url);
    if (!href) return null;
    return h("div", { class: "row" }, [
      h("div", { class: "label" }, [h("span", { text: label }), hint ? h("span", { class: "hint", text: hint }) : null]),
      h("a", { class: "link", href, target: "_blank", rel: "noopener noreferrer", text: displayUrl(href) }),
    ]);
  }

  _innerLink(label, hint, path) {
    return h("div", { class: "row clickable", onclick: () => this._navigate(path) }, [
      h("div", { class: "label" }, [h("span", { text: label }), hint ? h("span", { class: "hint", text: hint }) : null]),
      h("span", { class: "end" }, h("ha-icon", { icon: "mdi:chevron-right" })),
    ]);
  }

  // À propos général : versions de toutes les briques (chacune mène à son propre « À propos »).
  // Application Companion : état, ou QR code vers la page de redirection des stores.
  _companion() {
    const t = this._t;
    const devices = this._data.companion?.devices || 0;
    if (devices > 0) {
      return h("p", { class: "ok-label", style: "margin:4px 0 8px" }, [
        h("ha-icon", { icon: "mdi:cellphone-check" }),
        h("span", { text: t.companionInstalled.replace("{n}", String(devices)) }),
      ]);
    }
    const wrap = h("div", {}, h("p", { class: "help", text: t.companionMissing }));
    const box = h("div", { class: "companion" });
    const qr = h("div", { class: "qr" });
    const relative = this._data.hub.companion_url;
    if (relative) {
      const url = new URL(relative, window.location.origin).href;
      this._drawQr(qr, url);
      box.append(qr);
    }
    const links = h("div", { class: "store-links" }, [h("span", { class: "hint", text: t.companionLinks })]);
    for (const [label, href] of [
      ["App Store", "https://apps.apple.com/app/id1099568401"],
      ["Google Play", "https://play.google.com/store/apps/details?id=io.homeassistant.companion.android"],
      ["F-Droid", "https://f-droid.org/packages/io.homeassistant.companion.android.minimal/"],
    ]) {
      links.append(h("a", { class: "link", href, target: "_blank", rel: "noopener noreferrer", text: label }));
    }
    box.append(links);
    wrap.append(box, h("p", { class: "help", text: t.companionNetwork }));
    return wrap;
  }

  // QR code dessiné en SVG, élément par élément (encodeur MIT embarqué, sans CDN).
  async _drawQr(host, text) {
    try {
      const mod = await import(new URL("./qrcode-generator.mjs", import.meta.url).href);
      const qr = mod.default(0, "M");
      qr.addData(text);
      qr.make();
      const count = qr.getModuleCount();
      const NS = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(NS, "svg");
      svg.setAttribute("viewBox", `0 0 ${count + 8} ${count + 8}`);
      svg.setAttribute("shape-rendering", "crispEdges");
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", text);
      let d = "";
      for (let r = 0; r < count; r++) {
        for (let c = 0; c < count; c++) {
          if (qr.isDark(r, c)) d += `M${c + 4} ${r + 4}h1v1h-1z`;
        }
      }
      const path = document.createElementNS(NS, "path");
      path.setAttribute("d", d);
      path.setAttribute("fill", "#000");
      svg.append(path);
      host.append(svg);
    } catch (_err) {
      host.remove();
    }
  }

  _about() {
    const t = this._t;
    const data = this._data;
    const page = h("div", { class: "page" }, [h("h1", { text: t.aboutTitle }), h("p", { class: "sub", text: t.aboutSub })]);
    const versions = h("div", { class: "card" }, [h("h2", { text: t.integrations })]);
    for (const brick of data.bricks) {
      versions.append(
        h("div", { class: "row clickable", onclick: () => this._navigate(`${brick.domain}/about`) }, [
          h("div", { class: "label" }, [h("span", { text: brick.title }), brick.api ? h("span", { class: "hint", text: brick.api }) : null]),
          h("span", { class: "end" }, [h("span", { text: brick.version || "—" }), h("ha-icon", { icon: "mdi:chevron-right" })]),
        ])
      );
    }
    versions.append(
      h("div", { class: "row" }, [
        h("div", { class: "label" }, h("span", { text: `${t.core} (hub_sdr)` })),
        h("span", { class: "value", text: data.core_version }),
      ])
    );
    page.append(versions);
    const links = h("div", { class: "card" }, [h("h2", { text: t.links })]);
    for (const row of [
      this._link(t.site, t.siteSub, data.hub.site_url),
      this._link(t.substack, t.substackSub, data.hub.substack_url),
      this._link(t.github, t.githubSub, data.hub.github_url),
    ]) {
      if (row) links.append(row);
    }
    page.append(links);
    return page;
  }

  // À propos d'une brique : sa version, ses liens, et un renvoi vers l'à propos général.
  _brickAbout(domain) {
    const t = this._t;
    const data = this._data;
    const brick = this._brick(domain);
    if (!brick) return h("div", { class: "page" }, h("p", { class: "empty", text: t.unknownBrick }));
    const page = h("div", { class: "page" }, [
      h("h1", { text: t.aboutBrickTitle.replace("{name}", brick.title) }),
      h("p", { class: "sub", text: t.aboutBrickSub }),
    ]);
    const versions = h("div", { class: "card" }, [h("h2", { text: t.versions })]);
    versions.append(
      h("div", { class: "row" }, [
        h("div", { class: "label" }, [h("span", { text: brick.title }), brick.api ? h("span", { class: "hint", text: brick.api }) : null]),
        h("span", { class: "value", text: brick.version || "—" }),
      ]),
      h("div", { class: "row" }, [
        h("div", { class: "label" }, h("span", { text: `${t.core} (hub_sdr)` })),
        h("span", { class: "value", text: brick.core_version || data.core_version }),
      ])
    );
    page.append(versions);
    const links = h("div", { class: "card" }, [h("h2", { text: t.links })]);
    for (const row of [
      this._link(t.sheet, null, brick.substack_url),
      this._link(t.project, null, brick.documentation),
      this._link(t.issues, null, brick.documentation ? `${brick.documentation.replace(/\/$/, "")}/issues` : null),
      this._link(t.site, t.siteSub, data.hub.site_url),
      this._link(t.substack, t.substackSub, data.hub.substack_url),
    ]) {
      if (row) links.append(row);
    }
    page.append(links);
    // Double entrée : depuis une brique, l'à propos général ; il n'existe que dans le hub.
    if (!this._focus) {
      page.append(h("div", { class: "card" }, this._innerLink(t.aboutHub, t.aboutHubSub, "about")));
    } else if (data.grouped) {
      page.append(h("div", { class: "card" }, this._innerLink(t.aboutHub, t.aboutHubSub, `/${data.hub.url}/about`)));
    }
    return page;
  }

  // Compléments d'une brique : intégrations utiles et options, rangés par section.
  _complements(domain) {
    const t = this._t;
    const brick = this._brick(domain);
    if (!brick) return h("div", { class: "page" }, h("p", { class: "empty", text: t.unknownBrick }));
    const page = h("div", { class: "page" }, [
      h("h1", { text: t.complementsTitle.replace("{name}", brick.title) }),
      h("p", { class: "sub", text: t.complementsSub.replace("{name}", brick.title) }),
    ]);
    const sections = new Map();
    for (const item of brick.complements || []) {
      const key = item.section || "";
      if (!sections.has(key)) sections.set(key, []);
      sections.get(key).push(item);
    }
    for (const [title, items] of sections) {
      const card = h("div", { class: "card" }, title ? h("p", { class: "section-title", text: title }) : null);
      for (const item of items) {
        card.append(
          h("div", { class: "row" }, [
            h("div", { class: "label" }, [
              h("span", {}, [h("span", { text: item.name }), item.required ? h("span", { class: "tag", text: t.required }) : null]),
              item.description ? h("span", { class: "hint", text: item.description }) : null,
            ]),
            h("div", { class: "actions" }, this._complementAction(brick, item)),
          ])
        );
      }
      page.append(card);
    }
    return page;
  }

  _complementAction(brick, item) {
    const t = this._t;
    if (item.toggle_command) {
      const input = makeSwitch(item.name);
      input.disabled = true;
      const label = h("label", { class: "switch" }, input);
      const send = async (extra) => {
        input.disabled = true;
        try {
          const result = await this._hass.connection.sendMessagePromise({
            type: item.toggle_command,
            complement: item.id,
            ...extra,
          });
          input.checked = !!result?.enabled;
          input.title = "";
        } catch (_err) {
          if (extra) input.checked = !input.checked;
          input.title = t.toggleError;
        }
        input.disabled = false;
      };
      input.addEventListener("change", () => send({ enabled: input.checked }));
      send(null);
      return [label];
    }
    if (item.settings) {
      return [
        h("button", {
          class: "btn",
          text: t.settingsLabel,
          onclick: () => this._navigate(`/config/integrations/integration/${encodeURIComponent(brick.domain)}`),
        }),
      ];
    }
    if (item.state === "missing") {
      const href = safeUrl(item.install_url);
      return href ? [h("a", { class: "btn", href, target: "_blank", rel: "noopener noreferrer", text: t.install })] : [];
    }
    if (item.state === "not_configured") {
      return [
        h("button", {
          class: "btn",
          text: t.add,
          onclick: () => this._navigate(`/config/integrations/dashboard/add?domain=${encodeURIComponent(item.domain)}`),
        }),
      ];
    }
    if (item.state === "configured") {
      const out = [h("span", { class: "ok-label" }, [h("ha-icon", { icon: "mdi:check-circle" }), h("span", { text: t.installedLabel })])];
      if (item.brick && this._brick(item.brick)) {
        const target = this._focus ? `/${this._brick(item.brick).legacy_url}` : item.brick;
        out.push(h("button", { class: "btn", text: t.openLabel, onclick: () => this._navigate(target) }));
      }
      return out;
    }
    const href = safeUrl(item.url);
    return href ? [h("a", { class: "btn", href, target: "_blank", rel: "noopener noreferrer", text: t.openLabel })] : [];
  }

  _brickPage(domain, section) {
    const t = this._t;
    const brick = this._brick(domain);
    if (!brick) return h("div", { class: "page" }, h("p", { class: "empty", text: t.unknownBrick }));
    if (!brick.element || !brick.module_url) return h("div", { class: "page" }, h("p", { class: "empty", text: t.noPage }));
    const host = h("div", { class: "brick-host" });
    const current = section || brick.sections?.[0]?.id || null;
    this._mountBrick(brick, current, host);
    const star = this._starPrompt(brick);
    return star ? h("div", { class: "brick-wrap" }, [star, host]) : host;
  }

  // Invitation « étoile sur GitHub » (0.3.3) : fournie par le socle pour être identique
  // dans toutes les briques ; disparaît pour de bon après un clic sur l'un des deux boutons.
  _starPrompt(brick) {
    const url = safeUrl(brick.star_prompt?.url);
    if (!url || !url.startsWith("https://github.com/")) return null;
    const t = this._t;
    const box = h("div", { class: "star", role: "note" });
    const answer = (value) => {
      if (value === "star") window.open(url, "_blank", "noopener,noreferrer");
      brick.star_prompt = null;
      box.remove();
      this._hass.connection
        .sendMessagePromise({ type: "hub_sdr/star_prompt", domain: brick.domain, answer: value })
        .catch(() => {});
    };
    box.append(
      h("ha-icon", { icon: brick.icon || "mdi:star-outline" }),
      h("span", { class: "star-text", text: t.starText.replace("{title}", brick.title) }),
      h("span", { class: "star-actions" }, [
        h("button", { type: "button", class: "star-yes", onclick: () => answer("star") }, [
          h("ha-icon", { icon: "mdi:star-outline" }),
          h("span", { text: t.starButton }),
        ]),
        h("button", { type: "button", class: "star-no", text: t.starNo, onclick: () => answer("dismiss") }),
      ])
    );
    return box;
  }

  async _mountBrick(brick, section, host) {
    try {
      if (!customElements.get(brick.element)) {
        const url = safeUrl(brick.module_url);
        if (!url) throw new Error("module_url");
        await import(url);
        this._loaded[brick.domain] = brick.version;
      } else if (!this._loaded[brick.domain]) {
        this._loaded[brick.domain] = brick.version;
      }
      let el = this._elements[brick.domain];
      if (!el) {
        el = document.createElement(brick.element);
        this._elements[brick.domain] = el;
      }
      el.hub = {
        navigate: (path) => this._navigate(path),
        coreVersion: HUB_CORE_VERSION,
        lang: this._lang,
        embedded: true,
        basePath: this._focus ? this._prefix : `${this._prefix}/${brick.domain}`,
      };
      el.narrow = this._narrow;
      el.section = section;
      el.hass = this._hass;
      host.append(el);
    } catch (_err) {
      host.append(h("div", { class: "page" }, h("p", { class: "empty", text: this._t.loadError })));
    }
  }
}

if (!customElements.get(ELEMENT_NAME)) {
  customElements.define(ELEMENT_NAME, HubSdrPanel);
}
