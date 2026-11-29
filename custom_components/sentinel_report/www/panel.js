// Sentinel Report : page « Rapport » pour le Hub SDR.
// Les données ne sont jamais insérées comme du balisage : tout passe par textContent.
const ELEMENT = "sentinel-report-panel";

const TEXTS = {
  fr: {
    title: "Rapport",
    generated: "Dernier rapport",
    never: "aucun rapport pour l'instant",
    generate: "Générer maintenant",
    generating: "Génération…",
    copy: "Copier le rapport",
    copied: "Copié",
    initializing: "Démarrage récent de Home Assistant : le résultat n'est pas définitif.",
    masked: "Les données personnelles sont masquées (réglable dans les options).",
    unmasked: "Attention : le masquage des données personnelles est désactivé.",
    empty: "Aucun rapport depuis le démarrage. Lancez-en un avec « Générer maintenant ».",
    errors: "Erreurs Sentinel",
    warnings: "Avertissements Sentinel",
    spook: "Spook",
    repairs: "Réparations HA",
    total: "Total",
    path: "Fichier",
    error: "Impossible de lire le rapport.",
  },
  en: {
    title: "Report",
    generated: "Last report",
    never: "no report yet",
    generate: "Generate now",
    generating: "Generating…",
    copy: "Copy report",
    copied: "Copied",
    initializing: "Home Assistant just started: the result is not final.",
    masked: "Personal data is masked (can be changed in the options).",
    unmasked: "Warning: masking of personal data is turned off.",
    empty: "No report since startup. Run one with “Generate now”.",
    errors: "Sentinel errors",
    warnings: "Sentinel warnings",
    spook: "Spook",
    repairs: "HA repairs",
    total: "Total",
    path: "File",
    error: "Unable to read the report.",
  },
};

const STYLE = `
:host{display:block;padding:16px;box-sizing:border-box}
.wrap{max-width:960px;margin:0 auto}
.head{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between}
h2{margin:0;font-size:1.4em;font-weight:500}
.sub{color:var(--secondary-text-color);font-size:.9em;margin-top:4px}
.btns{display:flex;gap:8px;flex-wrap:wrap}
button{font:inherit;cursor:pointer;border:1px solid var(--divider-color);background:var(--card-background-color);color:var(--primary-text-color);border-radius:8px;padding:8px 14px}
button.primary{background:var(--primary-color);color:var(--text-primary-color,#fff);border-color:var(--primary-color)}
button[disabled]{opacity:.6;cursor:default}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0}
.card{background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:12px;padding:12px 14px}
.card .n{font-size:1.8em;font-weight:500}
.card .l{color:var(--secondary-text-color);font-size:.85em}
.card.error .n{color:var(--error-color)}
.card.warn .n{color:var(--warning-color)}
.note{background:var(--secondary-background-color);border-radius:8px;padding:8px 12px;margin:8px 0;font-size:.9em}
.note.warn{border-left:4px solid var(--warning-color)}
pre{background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:12px;padding:12px;overflow:auto;max-height:65vh;font-family:var(--code-font-family,monospace);font-size:.85em;white-space:pre;margin:12px 0 0}
.err{color:var(--error-color);margin-top:8px}
`;

class SentinelReportPanel extends HTMLElement {
  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._load();
    } else {
      const state = hass.states && hass.states["sensor.sentinel_report_problems"];
      const stamp = state ? state.last_updated : null;
      if (stamp && stamp !== this._stamp) {
        this._stamp = stamp;
        this._load();
      }
    }
  }
  set narrow(narrow) { this._narrow = narrow; }
  set section(section) { this._section = section; }
  set route(route) { this._route = route; }
  set hub(hub) { this._hub = hub; this._render(); }

  get _t() {
    const lang = String((this._hass && this._hass.language) || "");
    return lang.startsWith("fr") ? TEXTS.fr : TEXTS.en;
  }

  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "sentinel_report/report" });
      this._failed = false;
    } catch (err) {
      this._failed = true;
    }
    this._render();
  }

  async _generate() {
    this._busy = true;
    this._render();
    try {
      this._data = await this._hass.callWS({ type: "sentinel_report/generate" });
      this._failed = false;
    } catch (err) {
      this._failed = true;
    }
    this._busy = false;
    this._render();
  }

  async _copy() {
    try {
      await navigator.clipboard.writeText((this._data && this._data.report) || "");
      this._copied = true;
    } catch (err) {
      this._copied = false;
    }
    this._render();
    setTimeout(() => { this._copied = false; this._render(); }, 2000);
  }

  _el(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  _render() {
    if (!this._hass) return;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    const t = this._t;
    const data = this._data;
    const root = this.shadowRoot;
    root.textContent = "";
    const style = document.createElement("style");
    style.textContent = STYLE;
    const wrap = this._el("div", null, "wrap");

    const head = this._el("div", null, "head");
    const titleBox = this._el("div");
    titleBox.append(this._el("h2", t.title));
    const when = data && data.generated ? data.generated : t.never;
    titleBox.append(this._el("div", `${t.generated} : ${when}`, "sub"));
    const btns = this._el("div", null, "btns");
    const gen = this._el("button", this._busy ? t.generating : t.generate, "primary");
    gen.disabled = Boolean(this._busy);
    gen.addEventListener("click", () => this._generate());
    btns.append(gen);
    const copy = this._el("button", this._copied ? t.copied : t.copy);
    copy.disabled = !(data && data.report);
    copy.addEventListener("click", () => this._copy());
    btns.append(copy);
    head.append(titleBox, btns);
    wrap.append(head);

    if (this._failed) wrap.append(this._el("div", t.error, "err"));

    if (data) {
      const counts = data.counts || {};
      const cards = this._el("div", null, "cards");
      const add = (label, value, cls) => {
        const card = this._el("div", null, `card ${cls || ""}`);
        card.append(this._el("div", String(value), "n"), this._el("div", label, "l"));
        cards.append(card);
      };
      add(t.errors, counts.sentinel_errors || 0, counts.sentinel_errors ? "error" : "");
      add(t.warnings, counts.sentinel_warnings || 0, counts.sentinel_warnings ? "warn" : "");
      if (counts.spook_available) add(t.spook, counts.spook_issues || 0, counts.spook_issues ? "warn" : "");
      add(t.repairs, counts.ha_repairs || 0, counts.ha_repairs ? "warn" : "");
      add(t.total, counts.total || 0, "");
      wrap.append(cards);

      if (data.initializing) wrap.append(this._el("div", t.initializing, "note warn"));
      wrap.append(this._el("div", data.masked ? t.masked : t.unmasked, data.masked ? "note" : "note warn"));
      if (data.report_path) wrap.append(this._el("div", `${t.path} : ${data.report_path}`, "sub"));

      const pre = this._el("pre", data.report || t.empty);
      wrap.append(pre);
    }
    root.append(style, wrap);
  }
}

if (!customElements.get(ELEMENT)) customElements.define(ELEMENT, SentinelReportPanel);
