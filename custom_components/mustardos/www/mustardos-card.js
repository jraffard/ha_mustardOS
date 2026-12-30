/* MustardOS cards for Home Assistant: mustardos-card and mustardos-mini-card. */

const TEXTS = {
  en: {
    playing: "Playing", menu: "In the menus", off: "Off",
    now: "Now playing", last: "Most played", since: "For {t}",
    seen: "Switch it on to see it here", ready: "Ready to play",
    battery: "Battery", charging: "Charging", playtime: "Playtime",
    launches: "Launches", titles: "{n} titles", uptime: "Uptime",
    top: "Most played", storage: "Storage", free: "{n} GB free",
    missing: "No MustardOS console found. Add the MustardOS integration first.",
    device: "Console", name: "Name", show_top: "Show the most played games",
    show_storage: "Show the storage", scene: "Illustration",
    auto: "Follow the theme", day: "Day", night: "Night",
    hot: "High temperature: {n} °C", full: "{label}: {n} % used",
    temperature: "Temperature", battery_low: "Battery low: {n} %",
    d: "d", h: "h", min: "min",
  },
  fr: {
    playing: "En jeu", menu: "Dans les menus", off: "Éteinte",
    now: "En cours", last: "Le plus joué", since: "Depuis {t}",
    seen: "Allumez-la pour la voir ici", ready: "Prête à jouer",
    battery: "Batterie", charging: "En charge", playtime: "Temps de jeu",
    launches: "Lancements", titles: "{n} titres", uptime: "Allumée",
    top: "Les plus joués", storage: "Stockage", free: "{n} Go libres",
    missing: "Aucune console MustardOS trouvée. Ajoutez d'abord l'intégration MustardOS.",
    device: "Console", name: "Nom", show_top: "Afficher les jeux les plus joués",
    show_storage: "Afficher le stockage", scene: "Illustration",
    auto: "Suivre le thème", day: "Jour", night: "Nuit",
    hot: "Température élevée : {n} °C", full: "{label} : {n} % utilisés",
    temperature: "Température", battery_low: "Batterie faible : {n} %",
    d: "j", h: "h", min: "min",
  },
};

const BATTERY_LOW = 20;
const usable = (s) => s && !["unknown", "unavailable"].includes(s.state);

/* Alert thresholds, read from the alert sensors (set in the integration options). */
const thresholdsOf = (e) => ({
  temp: Number(e.overheating?.attributes.threshold ?? 85),
  warn: Number(e.storage_full?.attributes.warning_threshold ?? 80),
  bad: Number(e.storage_full?.attributes.alert_threshold ?? 90),
});
const storageLevel = (used, th) => (used > th.bad ? "bad" : used >= th.warn ? "warn" : null);

const textsFor = (language) => TEXTS[(language || "en").split("-")[0]] || TEXTS.en;

const escapeHtml = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );

/* "/roms/GBA/Game (USA) (Rev 1).gba" becomes "Game". */
const gameTitle = (raw) => {
  const base = String(raw ?? "")
    .replace(/^.*\/(?=[^/]+$)/, "")
    .replace(/\.(zip|7z|gba|gbc?|nes|sfc|smc|md|iso|cso|chd|pbp|cue|bin|n64|z64|nds|sh)$/i, "");
  return base.replace(/\s*[([][^)\]]*[)\]]/g, "").trim() || base;
};

const duration = (seconds, t) => {
  const minutes = Math.max(0, Math.floor(seconds / 60));
  const days = Math.floor(minutes / 1440);
  const hours = Math.floor((minutes % 1440) / 60);
  if (days) return `${days} ${t.d} ${hours} ${t.h}`;
  if (hours) return `${hours} ${t.h} ${String(minutes % 60).padStart(2, "0")}`;
  return `${minutes} ${t.min}`;
};

const ICONS = {
  pad: '<path d="M7 7h10a5 5 0 0 1 4.9 6l-.6 3a2.6 2.6 0 0 1-4.6 1L15 15H9l-1.700 2a2.600 2.600 0 0 1-4.600-1l-.6-3A5 5 0 0 1 7 7Z" fill="currentColor"/><path d="M8 9v4M6 11h4" stroke="var(--badge)" stroke-width="1.500" stroke-linecap="round"/><circle cx="15" cy="12" r="1" fill="var(--badge)"/><circle cx="17.500" cy="10" r="1" fill="var(--badge)"/>',
  bolt: '<path d="M13 2 5 14h6l-1 8 8-12h-6z" fill="currentColor"/>',
  warn: '<path d="M12 3 1.5 20.5h21z" fill="currentColor"/><path d="M12 9.5v5M12 17.5v.5" stroke="#fff" stroke-width="2" stroke-linecap="round"/>',
};
const icon = (name) => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;

/* ---------- Illustration ---------- */

const SCREENS = {
  playing: `
    <rect x="129" y="9" width="48" height="29" fill="#6db7f2"/>
    <rect x="135" y="13" width="9" height="2.500" fill="#fff"/><rect x="137" y="11" width="5" height="2" fill="#fff"/>
    <rect x="167" y="12" width="5" height="5" fill="#ffd54a"/>
    <path d="M129 32v-5h5v-4h7v4h5v5zM158 32v-7h6v-3h7v3h6v7z" fill="#4b9b5f"/>
    <rect x="129" y="32" width="48" height="2" fill="#7ed06a"/><rect x="129" y="34" width="48" height="4" fill="#9a5b36"/>
    <g class="coin"><rect x="155" y="19" width="3" height="4" fill="#ffd54a"/></g>
    <g class="hero"><rect x="148" y="25" width="4" height="2" fill="#d9412f"/><rect x="148" y="27" width="4" height="2" fill="#ffd2a8"/><rect x="148" y="29" width="4" height="3" fill="#2f55c4"/></g>`,
  menu: `
    <rect x="129" y="9" width="48" height="29" fill="#23242b"/>
    <rect x="132" y="11.500" width="14" height="2" rx="1" fill="#f2c230"/>
    <rect class="cursor" x="131" y="16" width="44" height="5" rx="1.500" fill="#d6a81c"/>
    <g fill="#8b8f9c"><rect x="133" y="23.500" width="22" height="2" rx="1"/><rect x="133" y="28.500" width="27" height="2" rx="1"/><rect x="133" y="33.500" width="18" height="2" rx="1"/></g>
    <rect x="133" y="17.500" width="25" height="2" rx="1" fill="#23242b"/>`,
  off: `<rect x="129" y="9" width="48" height="29" fill="#111318"/><path d="M129 9h20l-14 29h-6z" fill="#fff" opacity=".05"/>`,
};

const scene = (state, charging) => {
  const cartridges = ["#d5503f", "#3f7fd0", "#469a5b", "#e0a52b", "#7a57c2", "#36a0a3"]
    .map(
      (color, i) =>
        `<rect x="${209 + i * 7}" y="${i % 2 ? 15 : 13}" width="6" height="${i % 2 ? 16 : 18}" rx="1" fill="${color}"/><rect x="${210.5 + i * 7}" y="18" width="3" height="4" fill="#fff" opacity=".65"/>`,
    )
    .join("");
  const led = state === "off" && !charging ? "#555" : charging ? "#ff9d3c" : "#5fe07c";
  return `
  <svg class="scene" viewBox="0 0 260 90" aria-hidden="true">
    <defs><radialGradient id="glow"><stop offset="0" stop-color="var(--glow)" stop-opacity=".55"/><stop offset="1" stop-color="var(--glow)" stop-opacity="0"/></radialGradient></defs>
    <g fill="var(--stripe)"><rect x="66" width="8" height="80"/><rect x="94" width="8" height="80"/><rect x="122" width="8" height="80"/><rect x="150" width="8" height="80"/><rect x="178" width="8" height="80"/><rect x="206" width="8" height="80"/><rect x="234" width="8" height="80"/></g>
    ${state === "off" ? "" : '<circle class="glow" cx="153" cy="26" r="62" fill="url(#glow)"/>'}
    <g class="poster"><rect x="82" y="11" width="25" height="34" rx="1.500" fill="var(--frame)"/><rect x="84.500" y="13.500" width="20" height="29" fill="#3a2a63"/><circle cx="94.500" cy="24" r="5" fill="#f2c230"/><path d="m84.500 42.500 7-10 5 6 3-4 5 8z" fill="#7f5cc4"/></g>
    <rect x="205" y="31" width="49" height="3" rx="1" fill="var(--wood)"/>${cartridges}
    <rect x="70" y="66" width="190" height="14" fill="var(--wood-dark)"/><rect x="70" y="65" width="190" height="3" fill="var(--wood)"/>
    <g fill="#000" opacity=".22"><rect x="79" y="71" width="50" height="6" rx="1"/><rect x="138" y="71" width="50" height="6" rx="1"/><rect x="197" y="71" width="50" height="6" rx="1"/></g>
    <g><rect x="219" y="46" width="17" height="19" rx="3" fill="#e3b321"/><rect x="219" y="46" width="4" height="19" rx="2" fill="#fff" opacity=".3"/><rect x="218" y="42.500" width="19" height="4.500" rx="1.500" fill="#8a3b2c"/><rect x="221.500" y="51" width="12" height="9" rx="1" fill="#fff4cf"/><path d="M224.500 58v-4l3 2.500 3-2.500v4" fill="none" stroke="#8a3b2c" stroke-width="1.300"/></g>
    ${charging ? '<path d="M185 60c10 0 8 5 20 5h55" fill="none" stroke="var(--cable)" stroke-width="2"/><rect x="183" y="58" width="6" height="4" rx="1" fill="#d7d9de"/>' : ""}
    <g>
      <rect x="120" y="5" width="66" height="37" rx="4.500" fill="#4a4e5b"/><rect x="121" y="6" width="64" height="35" rx="3.500" fill="#2b2e37"/>
      ${SCREENS[state]}
      <rect x="126" y="41" width="54" height="4" rx="2" fill="#6a6f7e"/>
      <path d="M120 44h66l2 17a4.500 4.500 0 0 1-4.500 5h-61a4.500 4.500 0 0 1-4.500-5z" fill="#565b69"/><path d="M120 44h66l.3 2.500h-66.600z" fill="#7a8090"/>
      <path d="M130 48.500h3v3h3v3h-3v3h-3v-3h-3v-3h3z" fill="#23252d"/>
      <circle cx="173.500" cy="49.500" r="1.900" fill="#d5503f"/><circle cx="177.800" cy="53" r="1.900" fill="#e0a52b"/><circle cx="169.200" cy="53" r="1.900" fill="#3f7fd0"/><circle cx="173.500" cy="56.500" r="1.900" fill="#469a5b"/>
      <circle cx="144" cy="58.500" r="4" fill="#23252d"/><circle cx="144" cy="58" r="2.300" fill="#3d414d"/><circle cx="162" cy="58.500" r="4" fill="#23252d"/><circle cx="162" cy="58" r="2.300" fill="#3d414d"/>
      <rect x="146" y="49.500" width="5" height="1.800" rx=".9" fill="#23252d"/><rect x="155" y="49.500" width="5" height="1.800" rx=".9" fill="#23252d"/>
      <circle class="${charging ? "led" : ""}" cx="153" cy="47.500" r="1" fill="${led}"/>
    </g>
  </svg>`;
};

const STYLE = `
:host{display:block}
ha-card{display:block;overflow:hidden;container-type:inline-size;color:var(--primary-text-color);
  --tile:color-mix(in srgb,var(--primary-text-color) 7%,transparent);--soft:var(--secondary-text-color);
  --ink:color-mix(in srgb,var(--accent) 62%,var(--primary-text-color))}
.playing{--accent:#d6a81c}.menu{--accent:#3f9f68}.off{--accent:#8a8f99}
button{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;text-align:left;cursor:pointer;min-width:0}
button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.banner{position:relative;height:90px;overflow:hidden;background:linear-gradient(#edf2f8,#dbe5f0);
  --stripe:#c9d6e6;--frame:#fff;--wood:#c98f5f;--wood-dark:#a4703f;--floor:#b79678;--cable:#5b606c;--glow:#f7cf4d;--badge:#fff;--name:#17263a;--sub:#4c5d73;--pill:#ffffffc4}
.night{background:linear-gradient(#262c3a,#1d212c);--stripe:#29344b;--frame:#454b59;--wood:#75503a;--wood-dark:#523626;--floor:#2f2822;--cable:#9097a6;--badge:#333947;--name:#fff;--sub:#b9c0cd;--pill:#10141dc4}
.menu .banner{--glow:#6fc995}
.banner::after{content:"";position:absolute;inset:auto 0 0;height:10px;background:var(--floor);border-top:2px solid color-mix(in srgb,var(--floor) 75%,#fff 25%);box-sizing:border-box}
.scene{position:absolute;right:0;top:0;width:260px;height:90px;-webkit-mask-image:linear-gradient(90deg,transparent 58px,#000 80px);mask-image:linear-gradient(90deg,transparent 58px,#000 80px)}
.off .scene{filter:saturate(.75)}
.who{position:absolute;inset:0 0 10px 14px;display:flex;align-items:center;gap:10px;z-index:1;width:min(56%,calc(100% - 160px))}
.badge{flex:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:var(--badge);color:var(--accent);box-shadow:0 0 0 1px color-mix(in srgb,var(--sub) 35%,transparent)}
.ico{width:22px;height:22px}
.names{min-width:0;display:grid;gap:4px;justify-items:start}
.name{max-width:100%;font-size:16px;font-weight:500;line-height:1.2;color:var(--name);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pills{display:flex;gap:4px;max-width:100%}
.pill{display:inline-flex;align-items:center;gap:5px;min-width:0;font-size:11.5px;line-height:18px;padding:0 8px;border-radius:9px;background:var(--pill);color:var(--name);white-space:nowrap}
.pill span{overflow:hidden;text-overflow:ellipsis}
.pill i{flex:none;width:7px;height:7px;border-radius:50%;background:var(--accent)}
.pill .ico{width:11px;height:11px;margin:0 -2px;color:#e38a1f}
.body{display:grid;gap:10px;padding:12px}
.box{background:var(--tile);border-radius:14px;padding:12px}
.now{display:flex;align-items:center;gap:14px;width:100%;box-sizing:border-box}
.cart{flex:none;width:46px;height:50px}
.k{display:block;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--soft)}
.t{display:block;font-size:17px;font-weight:600;line-height:1.3;overflow-wrap:anywhere}
.s{display:block;font-size:13px;color:var(--ink)}
.now>span{min-width:0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(84px,1fr));gap:8px}
.tile{display:flex;flex-direction:column;justify-content:flex-start;background:var(--tile);border-radius:12px;padding:9px 11px;overflow:hidden}
.tile .l,.tile .x{display:block;font-size:12px;color:var(--soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tile .v{display:block;font-size:17px;font-weight:600;line-height:1.35;white-space:nowrap}
.gauge{display:block;height:4px;border-radius:2px;margin-top:6px;background:color-mix(in srgb,var(--primary-text-color) 14%,transparent);overflow:hidden}
.gauge b{display:block;height:100%;border-radius:2px;background:#d6a81c}
.gauge b.ok{background:#3f9f68}.gauge b.warn{background:#e38a1f}.gauge b.bad{background:#d5503f}
.alerts{display:grid;gap:6px}
.alert{display:flex;align-items:center;gap:8px;padding:8px 12px;border-radius:12px;font-size:13px;font-weight:600;color:#fff;background:#d5503f;overflow-wrap:anywhere}
.alert.warn{background:#e38a1f;color:#1b1b1b}
.alert .ico{flex:none;width:18px;height:18px}
.pill.alert.bad{background:#d5503f;color:#fff}.pill.alert.warn{background:#e38a1f;color:#1b1b1b}
.pill.alert .ico{color:inherit;margin:0}
h3{margin:0 0 6px;font-size:15px;font-weight:500}
.row{display:grid;grid-template-columns:18px 1fr auto;gap:2px 8px;align-items:baseline;padding:7px 0;border-top:1px solid color-mix(in srgb,var(--primary-text-color) 11%,transparent);font-size:14px}
.row .n{color:var(--soft);font-size:12px}
.row .g{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.row .d{color:var(--soft);font-size:13px;white-space:nowrap}
.row .gauge{grid-column:2/-1;margin-top:2px}
.disks{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:12px}
.disks button{display:block;font-size:13px}
.disks .l{display:flex;justify-content:space-between;gap:6px}
.disks .l span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.disks .l span:last-child{flex:none}
.disks .x{display:block;font-size:12px;color:var(--soft);margin-top:4px}
.empty{padding:16px}
@container (max-width:429px){.poster{display:none}}
@container (max-width:389px){.scene{right:-62px}.who{width:calc(100% - 132px);gap:8px;left:10px}.badge{display:none}.tiles{grid-template-columns:1fr 1fr}}
@media (prefers-reduced-motion:no-preference){
.hero{animation:hop 1.6s ease-in-out infinite}.coin{animation:blink 1.6s steps(2) infinite}.cursor{animation:pulse 2.4s ease-in-out infinite}
.glow{animation:pulse 4s ease-in-out infinite}.led{animation:pulse 1.8s ease-in-out infinite}
@keyframes hop{0%,55%,100%{transform:none}75%{transform:translateY(-6px)}}
@keyframes blink{50%{opacity:.35}}@keyframes pulse{50%{opacity:.6}}}
`;

const CARTRIDGE = `<svg class="cart" viewBox="0 0 46 50" aria-hidden="true"><path d="M4 2h38a3 3 0 0 1 3 3v40a3 3 0 0 1-3 3h-5v-4H9v4H4a3 3 0 0 1-3-3V5a3 3 0 0 1 3-3Z" fill="#8f94a3"/><path d="M1 9h5v30H1zM40 9h5v30h-5z" fill="#747988"/><rect x="8" y="8" width="30" height="28" rx="2" fill="#3a2a63"/><rect x="8" y="8" width="30" height="4" fill="#f2c230"/><circle cx="28" cy="19" r="4" fill="#ffd54a"/><path d="m8 36 9-12 6 7 4-4 11 9z" fill="#7f5cc4"/></svg>`;

/* ---------- Cards ---------- */

class MustardOSBase extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.addEventListener("click", (event) => {
      const entityId = event.target.closest("[data-entity]")?.dataset.entity;
      if (!entityId) return;
      this.dispatchEvent(
        new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }),
      );
    });
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = { show_top: true, show_storage: true, scene: "auto", ...config };
    this._key = undefined;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  connectedCallback() {
    this._timer = setInterval(() => {
      this._key = undefined;
      this._render();
    }, 60000);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
  }

  /* The entities of the chosen console, or of the first one. */
  _entities() {
    const all = Object.values(this._hass.entities || {}).filter((e) => e.platform === "mustardos");
    const device = this._config.device_id || all[0]?.device_id;
    const found = { storage: [], device };
    const classes = { battery: "battery", battery_charging: "charging", connectivity: "online", temperature: "temperature" };
    for (const entry of all) {
      const state = this._hass.states[entry.entity_id];
      if (entry.device_id !== device || !state) continue;
      const key = entry.translation_key || classes[state.attributes.device_class];
      if (key === "storage_used") found.storage.push(state);
      else if (key) found[key] = state;
    }
    return found;
  }

  _render() {
    if (!this._hass || !this._config) return;
    const e = this._entities();
    const dark = Boolean(this._hass.themes?.darkMode);
    const key = JSON.stringify([
      this._hass.language,
      dark,
      Object.values(e).flat().map((s) => (s?.entity_id ? [s.entity_id, s.state, s.attributes] : s)),
    ]);
    if (key === this._key) return;
    this._key = key;

    const t = textsFor(this._hass.language);
    if (!e.online) {
      this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card><div class="empty">${t.missing}</div></ha-card>`;
      return;
    }
    const on = e.online.state === "on";
    const playing = on && e.playing?.state === "on";
    const state = playing ? "playing" : on ? "menu" : "off";
    const model = {
      t,
      e,
      state,
      charging: on && e.charging?.state === "on",
      night: this._config.scene === "auto" ? dark : this._config.scene === "night",
      name: this._config.name || this._hass.devices?.[e.device]?.name_by_user || this._hass.devices?.[e.device]?.name || "MustardOS",
      game: playing ? gameTitle(e.running?.state) : "",
      since: playing && e.running ? duration((Date.now() - Date.parse(e.running.last_changed)) / 1000, t) : "",
      top: e.most_played?.attributes.top || [],
    };
    this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card class="${state}">${this._content(model)}</ha-card>`;
  }

  /* Alerts of the console: temperature, low battery and storage. */
  _alertItems({ t, e, charging }) {
    const items = [];
    const th = thresholdsOf(e);
    const temperature = Number(e.temperature?.state);
    if (usable(e.temperature) && temperature > th.temp) {
      items.push({ level: "bad", text: t.hot.replace("{n}", Math.round(temperature)) });
    }
    const level = Number(e.battery?.state);
    if (usable(e.battery) && !charging && level <= BATTERY_LOW) {
      items.push({ level: "warn", text: t.battery_low.replace("{n}", Math.round(level)) });
    }
    for (const s of e.storage) {
      const used = Number(s.state);
      const severity = Number.isNaN(used) ? null : storageLevel(used, th);
      if (severity) {
        items.push({
          level: severity,
          text: t.full.replace("{label}", escapeHtml(s.attributes.label)).replace("{n}", Math.round(used)),
        });
      }
    }
    return items;
  }

  _banner(m, pills = "") {
    return `<div class="banner ${m.night ? "night" : "day"}">${scene(m.state, m.charging)}
      <div class="who"><div class="badge">${icon("pad")}</div><div class="names">
        <div class="name" title="${escapeHtml(m.name)}">${escapeHtml(m.name)}</div>
        <div class="pills"><button class="pill" data-entity="${m.e.online.entity_id}"><i></i><span>${m.t[m.state]}</span></button></div>${pills}
      </div></div></div>`;
  }
}

class MustardOSCard extends MustardOSBase {
  static getConfigForm() {
    return configForm(true);
  }

  getCardSize() {
    return 8;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _content(m) {
    return `${this._banner(m)}<div class="body">${this._alerts(m)}${this._now(m)}${m.state === "off" ? "" : this._tiles(m)}${this._top(m)}${this._storage(m)}</div>`;
  }

  _alerts(m) {
    const items = this._alertItems(m);
    if (!items.length) return "";
    return `<div class="alerts">${items
      .map((i) => `<div class="alert ${i.level}" role="alert">${icon("warn")}<span>${i.text}</span></div>`)
      .join("")}</div>`;
  }

  _now({ t, e, state, game, since }) {
    const label = state === "playing" ? t.now : t[state];
    const title = state === "playing" ? game : state === "menu" ? t.ready : t.seen;
    const target = e.running ? `data-entity="${e.running.entity_id}"` : "";
    return `<button class="box now" ${target}>${state === "playing" ? CARTRIDGE : ""}<span><span class="k">${label}</span><span class="t">${escapeHtml(title)}</span>${since ? `<span class="s">${t.since.replace("{t}", since)}</span>` : ""}</span></button>`;
  }

  _tiles({ t, e, charging }) {
    const tile = (s, label, value, extra) =>
      `<button class="tile" data-entity="${s.entity_id}"><span class="l">${label}</span><span class="v">${value}</span>${extra}</button>`;
    const out = [];
    if (usable(e.battery)) {
      const level = Number(e.battery.state);
      out.push(
        tile(
          e.battery,
          charging ? t.charging : t.battery,
          `${Math.round(level)} %`,
          `<span class="gauge"><b class="${level > 20 || charging ? "ok" : "bad"}" style="width:${level}%"></b></span>`,
        ),
      );
    }
    if (usable(e.playtime)) {
      const factor = { s: 1, min: 60, h: 3600, d: 86400 }[e.playtime.attributes.unit_of_measurement] || 1;
      const hours = Math.floor((Number(e.playtime.state) * factor) / 3600);
      out.push(tile(e.playtime, t.playtime, `${hours} ${t.h}`, usable(e.titles) ? `<span class="x">${t.titles.replace("{n}", escapeHtml(e.titles.state))}</span>` : ""));
    }
    if (usable(e.temperature)) {
      const hot = Number(e.temperature.state) > thresholdsOf(e).temp;
      const value = `<span${hot ? ' style="color:#d5503f"' : ""}>${Math.round(Number(e.temperature.state))} °C</span>`;
      out.push(tile(e.temperature, t.temperature, value, ""));
    }
    if (usable(e.launches)) out.push(tile(e.launches, t.launches, escapeHtml(e.launches.state), ""));
    if (usable(e.last_boot)) {
      out.push(tile(e.last_boot, t.uptime, duration((Date.now() - Date.parse(e.last_boot.state)) / 1000, t), ""));
    }
    return out.length ? `<div class="tiles">${out.join("")}</div>` : "";
  }

  _top({ t, e, top }) {
    if (!this._config.show_top || !top.length) return "";
    const longest = Math.max(...top.map((g) => g.time), 1);
    return `<div class="box"><h3>${t.top}</h3>${top
      .map(
        (g, i) =>
          `<div class="row"><span class="n">${i + 1}</span><span class="g" title="${escapeHtml(g.name)}">${escapeHtml(gameTitle(g.name))}</span><span class="d">${duration(g.time, t)}</span><span class="gauge"><b style="width:${(Number(g.time) / longest) * 100}%"></b></span></div>`,
      )
      .join("")}</div>`;
  }

  _storage({ t, e }) {
    const disks = e.storage.filter((s) => !Number.isNaN(Number(s.state)));
    if (!this._config.show_storage || !disks.length) return "";
    const number = new Intl.NumberFormat(this._hass.language, { maximumFractionDigits: 1 });
    return `<div class="box"><h3>${t.storage}</h3><div class="disks">${disks
      .map((s) => {
        const used = Number(s.state);
        const free = number.format((s.attributes.free_bytes || 0) / 1e9);
        return `<button data-entity="${s.entity_id}"><span class="l"><span>${escapeHtml(s.attributes.label)}</span><span>${Math.round(used)} %</span></span><span class="gauge"><b class="${storageLevel(used, thresholdsOf(e)) ?? ""}" style="width:${used}%"></b></span><span class="x">${t.free.replace("{n}", free)}</span></button>`;
      })
      .join("")}</div></div>`;
  }
}

class MustardOSMiniCard extends MustardOSBase {
  static getConfigForm() {
    return configForm(false);
  }

  getCardSize() {
    return 2;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _content(m) {
    const { e, state, game, charging } = m;
    const chips = this._alertItems(m).map(
      (a) => `<span class="pill alert ${a.level}">${icon("warn")}<span>${a.text}</span></span>`,
    );
    if (game) chips.push(`<button class="pill" data-entity="${e.running.entity_id}"><span>${escapeHtml(game)}</span></button>`);
    if (state !== "off" && e.battery) {
      chips.push(`<button class="pill" style="flex:none" data-entity="${e.battery.entity_id}">${charging ? icon("bolt") : ""}${escapeHtml(e.battery.state)} %</button>`);
    }
    return this._banner(m, chips.length ? `<div class="pills">${chips.join("")}</div>` : "");
  }
}

const configForm = (full) => {
  const t = textsFor(document.querySelector("home-assistant")?.hass?.language || navigator.language);
  const schema = [
    { name: "device_id", selector: { device: { integration: "mustardos" } } },
    { name: "name", selector: { text: {} } },
    {
      name: "scene",
      selector: {
        select: { mode: "dropdown", options: ["auto", "day", "night"].map((value) => ({ value, label: t[value] })) },
      },
    },
  ];
  if (full) {
    schema.push({ name: "show_top", selector: { boolean: {} } }, { name: "show_storage", selector: { boolean: {} } });
  }
  return { schema, computeLabel: (field) => t[field.name === "device_id" ? "device" : field.name] };
};

if (!customElements.get("mustardos-card")) {
  customElements.define("mustardos-card", MustardOSCard);
  customElements.define("mustardos-mini-card", MustardOSMiniCard);
  window.customCards = window.customCards || [];
  window.customCards.push(
    { type: "mustardos-card", name: "MustardOS", preview: true, description: "Console, game, playtime and storage." },
    { type: "mustardos-mini-card", name: "MustardOS mini", preview: true, description: "Compact MustardOS banner." },
  );
}
