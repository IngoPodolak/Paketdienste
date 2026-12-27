/*
 * Paketdienste – Karte für die gleichnamige Home-Assistant-Integration.
 * https://github.com/IngoPodolak/Paketdienste
 */
const VERSION = "0.1.10";
const ICONS = {"box":"M21,16.5C21,16.88 20.79,17.21 20.47,17.38L12.57,21.82C12.41,21.94 12.21,22 12,22C11.79,22 11.59,21.94 11.43,21.82L3.53,17.38C3.21,17.21 3,16.88 3,16.5V7.5C3,7.12 3.21,6.79 3.53,6.62L11.43,2.18C11.59,2.06 11.79,2 12,2C12.21,2 12.41,2.06 12.57,2.18L20.47,6.62C20.79,6.79 21,7.12 21,7.5V16.5M12,4.15L10.11,5.22L16,8.61L17.96,7.5L12,4.15M6.04,7.5L12,10.85L13.96,9.75L8.08,6.35L6.04,7.5M5,15.91L11,19.29V12.58L5,9.21V15.91M19,15.91V9.21L13,12.58V19.29L19,15.91Z","plus":"M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z","history":"M13.5,8H12V13L16.28,15.54L17,14.33L13.5,12.25V8M13,3A9,9 0 0,0 4,12H1L4.96,16.03L9,12H6A7,7 0 0,1 13,5A7,7 0 0,1 20,12A7,7 0 0,1 13,19C11.07,19 9.32,18.21 8.06,16.94L6.64,18.36C8.27,20 10.5,21 13,21A9,9 0 0,0 22,12A9,9 0 0,0 13,3","refresh":"M17.65,6.35C16.2,4.9 14.21,4 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C15.73,20 18.84,17.45 19.73,14H17.65C16.83,16.33 14.61,18 12,18A6,6 0 0,1 6,12A6,6 0 0,1 12,6C13.66,6 15.14,6.69 16.22,7.78L13,11H20V4L17.65,6.35Z","tag":"M21.41 11.58L12.41 2.58A2 2 0 0 0 11 2H4A2 2 0 0 0 2 4V11A2 2 0 0 0 2.59 12.42L11.59 21.42A2 2 0 0 0 13 22A2 2 0 0 0 14.41 21.41L21.41 14.41A2 2 0 0 0 22 13A2 2 0 0 0 21.41 11.58M13 20L4 11V4H11L20 13M6.5 5A1.5 1.5 0 1 1 5 6.5A1.5 1.5 0 0 1 6.5 5Z","truck":"M18,18.5A1.5,1.5 0 0,1 16.5,17A1.5,1.5 0 0,1 18,15.5A1.5,1.5 0 0,1 19.5,17A1.5,1.5 0 0,1 18,18.5M19.5,9.5L21.46,12H17V9.5M6,18.5A1.5,1.5 0 0,1 4.5,17A1.5,1.5 0 0,1 6,15.5A1.5,1.5 0 0,1 7.5,17A1.5,1.5 0 0,1 6,18.5M20,8H17V4H3C1.89,4 1,4.89 1,6V17H3A3,3 0 0,0 6,20A3,3 0 0,0 9,17H15A3,3 0 0,0 18,20A3,3 0 0,0 21,17H23V12L20,8Z","van":"M3,4A2,2 0 0,0 1,6V17H3A3,3 0 0,0 6,20A3,3 0 0,0 9,17H15A3,3 0 0,0 18,20A3,3 0 0,0 21,17H23V12L20,8H17V4M10,6L14,10L10,14V11H4V9H10M17,9.5H19.5L21.47,12H17M6,15.5A1.5,1.5 0 0,1 7.5,17A1.5,1.5 0 0,1 6,18.5A1.5,1.5 0 0,1 4.5,17A1.5,1.5 0 0,1 6,15.5M18,15.5A1.5,1.5 0 0,1 19.5,17A1.5,1.5 0 0,1 18,18.5A1.5,1.5 0 0,1 16.5,17A1.5,1.5 0 0,1 18,15.5Z","store":"M5.06 3C4.63 3 4.22 3.14 3.84 3.42C3.46 3.7 3.24 4.06 3.14 4.5L2.11 8.91C1.86 10 2.06 10.92 2.69 11.73C2.81 11.85 2.93 11.97 3.04 12.07C3.63 12.64 4.28 13 5.22 13C6.16 13 6.91 12.59 7.47 12.05C8.1 12.67 8.86 13 9.8 13C10.64 13 11.44 12.63 12 12.07C12.68 12.7 13.45 13 14.3 13C15.17 13 15.91 12.67 16.54 12.05C17.11 12.62 17.86 13 18.81 13C19.76 13 20.43 12.65 21 12.06C21.09 11.97 21.18 11.87 21.28 11.77C21.94 10.95 22.14 10 21.89 8.91L20.86 4.5C20.73 4.06 20.5 3.7 20.13 3.42C19.77 3.14 19.38 3 18.94 3M18.89 4.97L19.97 9.38C20.06 9.81 19.97 10.2 19.69 10.55C19.44 10.86 19.13 11 18.75 11C18.44 11 18.17 10.9 17.95 10.66C17.73 10.43 17.61 10.16 17.58 9.84L16.97 5M5.06 5H7.03L6.42 9.84C6.3 10.63 5.91 11 5.25 11C4.84 11 4.53 10.86 4.31 10.55C4.03 10.2 3.94 9.81 4.03 9.38M9.05 5H11V9.7C11 10.05 10.89 10.35 10.64 10.62C10.39 10.88 10.08 11 9.7 11C9.36 11 9.07 10.88 8.84 10.59C8.61 10.3 8.5 10 8.5 9.66V9.5M13 5H14.95L15.5 9.5C15.58 9.92 15.5 10.27 15.21 10.57C14.95 10.87 14.61 11 14.2 11C13.89 11 13.61 10.88 13.36 10.62C13.11 10.35 13 10.05 13 9.7M3 14.03V19C3 20.11 3.89 21 5 21C9.67 21 14.33 21 19 21C20.1 21 21 20.11 21 19V14.05C20.45 14.63 19.75 14.96 19 15C18 15.03 17.25 14.74 16.54 14.05C15.94 14.65 15.14 15 14.3 15C13.4 15 12.6 14.64 12 14.07C11.43 14.64 10.65 15 9.78 15C8.87 15 8.07 14.65 7.47 14.05C6.89 14.64 6.1 15 5.23 15C4.33 15 3.66 14.65 3 14.03Z","check":"M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z","back":"M19,7V11H5.83L9.41,7.41L8,6L2,12L8,18L9.41,16.58L5.83,13H21V7H19Z","alert":"M11,15H13V17H11V15M11,7H13V13H11V7M12,2C6.47,2 2,6.5 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20Z","home":"M10,20V14H14V20H19V12H22L12,3L2,12H5V20H10Z","open":"M14,3V5H17.59L7.76,14.83L9.17,16.24L19,6.41V10H21V3M19,19H5V5H12V3H5C3.89,3 3,3.9 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V12H19V19Z","pencil":"M20.71,7.04C21.1,6.65 21.1,6 20.71,5.63L18.37,3.29C18,2.9 17.35,2.9 16.96,3.29L15.12,5.12L18.87,8.87M3,17.25V21H6.75L17.81,9.93L14.06,6.18L3,17.25Z","trash":"M9,3V4H4V6H5V19A2,2 0 0,0 7,21H17A2,2 0 0,0 19,19V6H20V4H15V3H9M7,6H17V19H7V6M9,8V17H11V8H9M13,8V17H15V8H13Z","close":"M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z"};
const LOGO = "/api/paketdienste/logo/";
const TYPES = [["dhl", "DHL"], ["dpd", "DPD"], ["gls", "GLS"], ["hermes", "Hermes"], ["ups", "UPS"], ["fedex", "FedEx"], ["amazon", "Amazon"], ["joybuy", "Joybuy"]];

const DE = {
  parcels: "Pakete", none: "Keine Pakete", noneSub: "Gerade ist nichts unterwegs", missing: "Paketdienste ist nicht eingerichtet",
  comes: (c) => `${c} kommt heute`, come: (n) => `${n} kommen heute`, from: (t) => `ab ${t}`, during: "im Laufe des Tages",
  ready: (n) => `${n} abholbereit`, pick: (n) => `${n} abholen`, until: (d) => `bis ${d}`, onway: (n) => `${n} unterwegs`,
  next: (d) => `Nächstes ${d}`, nodate: "Termin noch offen", stops: (n, m) => `${m ? "über " : ""}${n} ${n === 1 && !m ? "Stopp" : "Stopps"}`, nextStop: "Nächster Stopp",
  today: "Heute", tomorrow: "Morgen", dToday: "heute", dTomorrow: "morgen", clock: "Uhr", pickup: "Abholen", later: "Später", delivered: "Zugestellt",
  open: (c) => `Bei ${c} öffnen`, rename: "Umbenennen", done: "Als zugestellt abhaken", remove: "Entfernen", refresh: "Aktualisieren", add: "Hinzufügen", save: "Speichern", cancel: "Abbrechen",
  number: "Sendungsnummer", carrier: "Dienst", auto: "Automatisch erkennen", name: "Name (optional)", newName: "Name", sure: "Dieses Paket dauerhaft ausblenden?", yes: "Entfernen",
  expected: "Zustellung erwartet", late: "Hätte schon da sein sollen", mailAuth: "Anmeldung am Postfach abgelehnt. Bitte in den Einstellungen neu anmelden.", mailConn: "Postfach gerade nicht erreichbar.",
  close: "Schließen", noHistory: "Noch keine Stationen bekannt.", via: (s) => `über ${s}`, mode: "Ansicht", path: "Ziel der Kachel (z. B. #Pakete)", entity: "Sensor (leer = automatisch)",
  modes: { tile: "Kachel", popup: "Pop-up-Inhalt", calendar: "Wochenkalender" },
  status: { registered: "Angekündigt", in_transit: "Unterwegs", out_for_delivery: "In Zustellung", at_pickup_point: "Abholbereit", delivered: "Zugestellt", returning: "Geht zurück", problem: "Problem", unknown: "Unterwegs" },
};
const EN = {
  parcels: "Parcels", none: "No parcels", noneSub: "Nothing on the way right now", missing: "Paketdienste is not set up",
  comes: (c) => `${c} arrives today`, come: (n) => `${n} arriving today`, from: (t) => `from ${t}`, during: "during the day",
  ready: (n) => `${n} to collect`, pick: (n) => `${n} to collect`, until: (d) => `until ${d}`, onway: (n) => `${n} on the way`,
  next: (d) => `Next ${d}`, nodate: "No date yet", stops: (n, m) => `${m ? "over " : ""}${n} ${n === 1 && !m ? "stop" : "stops"}`, nextStop: "Next stop",
  today: "Today", tomorrow: "Tomorrow", dToday: "today", dTomorrow: "tomorrow", clock: "", pickup: "Collect", later: "Later", delivered: "Delivered",
  open: (c) => `Open at ${c}`, rename: "Rename", done: "Mark as delivered", remove: "Remove", refresh: "Refresh", add: "Add", save: "Save", cancel: "Cancel",
  number: "Tracking number", carrier: "Carrier", auto: "Detect automatically", name: "Name (optional)", newName: "Name", sure: "Hide this parcel permanently?", yes: "Remove",
  expected: "Delivery expected", late: "Should have arrived already", mailAuth: "Mailbox sign-in was rejected. Please sign in again in the settings.", mailConn: "Mailbox cannot be reached right now.",
  close: "Close", noHistory: "No events known yet.", via: (s) => `via ${s}`, mode: "View", path: "Target of the tile (e.g. #Parcels)", entity: "Sensor (empty = automatic)",
  modes: { tile: "Tile", popup: "Pop-up content", calendar: "Week calendar" },
  status: { registered: "Announced", in_transit: "On the way", out_for_delivery: "Out for delivery", at_pickup_point: "Ready to collect", delivered: "Delivered", returning: "Returning", problem: "Problem", unknown: "On the way" },
};

const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const icon = (n, s = 20) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="${ICONS[n]}"/></svg>`;
const color = (v) => (/^#[0-9a-f]{6}$/i.test(v || "") ? v : "#9aa0a6");
const link = (v) => (/^https:\/\//.test(v || "") ? v : null);
const dayKey = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const plus = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
const parseDay = (v) => { const [y, m, d] = v.split("-").map(Number); return new Date(y, m - 1, d); };

// >>> ha-design v5: gemeinsame Designs für alle Karten. Gewählt wird zentral (Rondo oder Stil-Umschalter) oder je Karte mit „design“. Jede Karte bringt den Baustein selbst mit und funktioniert auch allein.
const HA_DESIGN = (() => {
  // Karten mit älterem Baustein bekommen jede Wahl weitergereicht
  const W = globalThis, prior = W.__haDesign; if (prior?.v >= 5) return prior;
  const LIST = ["none", "dark", "light", "oled", "mirror", "frosted", "frosted_light", "liquid", "glow"];
  const NAMES = {
    de: { none: "Standard", dark: "Dunkel", light: "Hell", oled: "OLED", mirror: "Smart Mirror", frosted: "Frosted Glass", frosted_light: "Frosted Hell", liquid: "Liquid Glass", glow: "Window Glow", auto: "Wie das Dashboard", label: "Design" },
    en: { none: "Default", dark: "Dark", light: "Light", oled: "OLED", mirror: "Smart mirror", frosted: "Frosted glass", frosted_light: "Frosted light", liquid: "Liquid glass", glow: "Window glow", auto: "Same as dashboard", label: "Design" },
  };
  // Farben: Kachel, Knopf, Schrift, Nebenschrift, Rand, Hintergrund der Ansicht
  const P = {
    dark: ["#1d1e22", "#303137", "#f2f3f5", "#a2a5ad", "transparent", "#111214"],
    light: ["#ffffff", "#e9ecf0", "#12151b", "#4c525e", "transparent", "#eef1f5"],
    oled: ["#000000", "transparent", "#f6f7f9", "#9a9da6", "transparent", "#000000"],
    mirror: ["#000000", "transparent", "#f6f7f9", "#9a9da6", "#1d1e22", "#000000"],
  };
  const CHROMIUM = /Chrome\//.test(W.navigator?.userAgent || "");
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)).join(","), glass = (s) => ["frosted", "frosted_light", "liquid", "glow"].includes(s), bright = (s) => s === "light" || s === "frosted_light";
  const norm = (d) => { const s = LIST.includes(d?.style) ? d.style : "none"; const a0 = d?.alpha ?? (d?.transparency != null ? Math.max(0.04, Math.min(0.95, (100 - d.transparency) / 100)) : 0.4); return { style: s, alpha: s === "glow" ? Math.max(0.3, a0) : s === "frosted_light" ? Math.max(0.5, a0) : a0, blur: d?.blur ?? 20 }; };
  /** Milchglas ohne Dauerlast: Hinter allen Kacheln liegt ein einziges, vorab unscharf gerechnetes Hintergrundbild, ausgestanzt in ihrer Form. Beim Scrollen wandert nur die Schablone. Wo das nicht geht, gilt die echte Unschärfe. In Fenstern (off) ist der Grund schon matt. */
  const FROST = { filter: (b) => `var(--ha-frost-f,blur(${b}px))`, off: "--ha-frost-f:none;--ha-ice:off" };
  /** Alle Variablen, die Home Assistant, Bubble Card und die eigenen Karten auswerten. */
  function vars(d) {
    const { style: s, alpha: a, blur: b } = norm(d); if (s === "none") return {};
    const L = bright(s), p = P[s] || (L ? P.light : P.dark), ga = L ? Math.max(0.5, a) : a, c = L ? "255,255,255" : s === "frosted" ? "22,24,28" : "16,18,25", ink = glass(s) && !L ? "#ffffff" : p[2], mut = glass(s) ? (L ? "#363c47" : "#dcdee5") : p[3];
    const card = s === "liquid" ? `linear-gradient(135deg,rgba(255,255,255,${Math.min(0.3, a * 0.5 + 0.06)}),rgba(255,255,255,.02) 55%,rgba(0,0,0,${Math.min(0.6, a)}))` : glass(s) ? `rgba(${c},${ga})` : p[0];
    const btn = glass(s) ? (L ? "rgba(255,255,255,.8)" : s === "frosted" ? "rgba(15,15,15,.2)" : s === "liquid" ? GLASS.btn : "rgba(255,255,255,.15)") : p[1], solid = glass(s) ? (L ? "#f7f9fc" : "#1c1e23") : p[0], edge = s === "frosted" || s === "frosted_light" ? "transparent" : glass(s) ? (s === "liquid" ? "rgba(255,255,255,.28)" : "rgba(255,255,255,.08)") : p[4];
    const v = {
      "--ha-design": s, "--ha-card-background": card, "--card-background-color": solid, "--ha-card-border-color": edge, "--ha-card-border-width": edge === "transparent" ? "0px" : "1px", "--ha-card-box-shadow": s === "light" ? "0 1px 5px rgba(30,40,60,.08)" : s === "liquid" ? "inset 1px 1px 1px rgba(255,255,255,.35),inset -1px -1px 1px rgba(255,255,255,.1)" : "none",
      "--ha-card-backdrop-filter": s === "liquid" ? GLASS.blur(b) : s === "glow" ? `blur(${b}px) saturate(1.3)` : glass(s) ? FROST.filter(b) : "none",
      "--primary-text-color": ink, "--secondary-text-color": mut, "--rgb-primary-text-color": rgb(ink), "--secondary-background-color": glass(s) ? btn : s === "oled" ? "#1c1d21" : p[1] === "transparent" ? "#101114" : p[1], "--divider-color": L ? "rgba(20,30,50,.14)" : "rgba(255,255,255,.13)", "--ha-badge-background-color": card,
      "--bubble-main-background-color": card, "--bubble-button-main-background-color": card, "--bubble-secondary-background-color": btn, "--bubble-icon-background-color": btn, "--bubble-sub-button-background-color": btn, "--bubble-pop-up-main-background-color": glass(s) ? card : p[5], "--bubble-border": edge === "transparent" ? "none" : `1px solid ${edge}`, "color-scheme": L ? "light" : "dark",
    };
    if (!glass(s)) v["--primary-background-color"] = p[5];
    return v;
  }
  /** Liquid Glass nach dem Vorbild des iPhones: klar, heller Lichtsaum, Lichtbrechung am Rand. d ist die Abdunklung. */
  const GLASS = { face: (a) => `linear-gradient(135deg,rgba(255,255,255,.1),rgba(255,255,255,.02) 45%,rgba(255,255,255,.06)),rgba(0,0,0,${(a * 0.4).toFixed(3)})`, rim: "inset 0 0 0 .5px rgba(255,255,255,.26),inset 1px 1px 1.5px rgba(255,255,255,.55),inset -1px -1px 1.5px rgba(255,255,255,.3),0 2px 8px rgba(0,0,0,.28)", btn: "rgba(0,0,0,.3)", ink: "0 0 3px rgba(0,0,0,.45),0 1px 2px rgba(0,0,0,.35)", blur: (b) => `blur(${Math.max(1, Math.round(b / 7))}px) saturate(1.35)` };
  const bg = (s) => (s === "frosted_light" ? "linear-gradient(160deg,#d3e2f3,#e9edf4 50%,#f0dfe8) fixed" : P[s]?.[5]);
  const dash = () => (W.location?.pathname || "").split("/")[1] || "lovelace";
  let ud; const live = {};
  /** Was auf diesem Dashboard gerade gilt: Vorschau im Umschalter, sonst die gespeicherte Wahl. */
  let fb; const stored = (d = dash()) => (ud ? ud[d] ?? ud["*"] ?? null : undefined), now = () => norm(live[dash()] ?? stored() ?? fb);
  /** Vorgabe, solange der Benutzer noch nichts gewählt hat. */
  const fallback = (x) => { prior?.fallback?.(x); if (JSON.stringify(x) !== JSON.stringify(fb)) { fb = x; ping(); } };
  /** Zentrale Wahl speichern, für dieses oder für alle Dashboards. Hintergrundbilder bleiben je Dashboard erhalten. */
  const save = async (h, v, everywhere) => { const u = { ...((await h.callWS({ type: "frontend/get_user_data", key: "hc_glass" }))?.value || {}) }, d = dash(), k = { style: v.style, transparency: v.transparency, blur: v.blur, central: true, t: Date.now() }; u[d] = { ...u["*"], ...u[d], ...v, central: true, t: Date.now() }; if (everywhere) { for (const x of Object.keys(u)) u[x] = { ...u[x], ...k }; u["*"] = k; } await h.callWS({ type: "frontend/set_user_data", key: "hc_glass", value: u }); if (everywhere && h.user?.is_admin) h.callWS({ type: "frontend/set_system_data", key: "hc_glass", value: k }).catch(() => {}); ud = u; W.dispatchEvent(new Event("ha-design-store")); ping(); return u[d]; };
  /** Ansicht einfärben: gilt nach einer zentralen Wahl auch ohne Stil-Umschalter auf dem Dashboard, dann auch für fremde Karten. */
  const VIEW = /^HUI-(SECTIONS|MASONRY|PANEL|SIDEBAR)-VIEW$/; let drawn = [];
  const find = (n, out = [], k = 0) => { if (n && k < 9) for (const e of n.querySelectorAll("*")) { if (VIEW.test(e.tagName) || e.tagName === "HUI-VIEW-BACKGROUND") out.push(e); else if (e.shadowRoot && /^(HA-PANEL|HOME-ASSISTANT|HUI-|PARTIAL)/.test(e.tagName)) find(e.shadowRoot, out, k + 1); } return out; };
  const picture = (b) => (!b ? undefined : (host()?.__haDesign?.picture || W.__haDesign.picture)?.(b) || (/^(\/|https?:)/.test(b) ? `center / cover no-repeat fixed url(${JSON.stringify(b)})` : undefined));
  const chosen = () => { const c = stored(); return c ? (c.central ? c : null) : ud && fb; };
  const paint = () => {
    if (!W.document?.querySelector) return; for (const [e, k, v] of drawn) if (e.style.getPropertyValue(k) === v) e.style.removeProperty(k); drawn = [];
    const c = chosen(); if (live[dash()] || !c) return; const n = norm(c), black = n.style === "oled" || n.style === "mirror", b = (black ? "#000000" : picture(c.background)) || bg(n.style), put = (e, k, v) => { e.style.setProperty(k, v, k === "--view-background" ? "important" : ""); drawn.push([e, k, e.style.getPropertyValue(k)]); };
    for (const e of find(document.querySelector("home-assistant")?.shadowRoot)) if (VIEW.test(e.tagName)) for (const [k, v] of Object.entries(vars(n))) put(e, k, v); else if (b) put(e, "--view-background", b);
  };
  // ---------- Milchglas-Ebene ----------
  const roots = new Set(), sels = new WeakMap(), eyed = new WeakSet(); let plate, native = [], cutKey = "", due = false, pro;
  const see = (e) => { if (e && !eyed.has(e)) { eyed.add(e); (pro ??= new ResizeObserver(stamp)).observe(e); } };
  const stamp = () => { if (!due && plate) { due = true; requestAnimationFrame(cut); } };
  /** Glasflächen (sel) einer Karte anmelden. */
  const pane = (root, sel) => { if (!W.document || !root || !sel || sels.has(root)) return; sels.set(root, sel); roots.add(new WeakRef(root)); if (plate) { see(root.host); requestAnimationFrame(stamp); } };
  /** Schablone aus den Umrissen aller sichtbaren Glasflächen. */
  const cut = () => {
    due = false; if (!plate?.isConnected) return; const o = plate.getBoundingClientRect(), L = []; let d = "";
    for (const w of roots) { const r = w.deref(); if (!r) { roots.delete(w); continue; } if (r.host.isConnected) { see(r.host); L.push(...r.querySelectorAll(sels.get(r))); } }
    for (const e of [...L, ...native]) {
      if (!e.isConnected) continue; const c = getComputedStyle(e); if (c.getPropertyValue("--ha-ice").trim() !== "on" || (/^rgba\(.*, 0\)$/.test(c.backgroundColor) && c.backgroundImage === "none") || c.visibility === "hidden" || c.opacity === "0") continue; see(e);
      const b = e.getBoundingClientRect(), w = b.width, h = b.height; if (w < 1 || h < 1) continue; const x = b.x - o.x, y = b.y - o.y, f = (v) => Math.max(0, Math.min(parseFloat(v) || 0, w / 2, h / 2)), n = (v) => +v.toFixed(1), [p, q, r, s] = [c.borderTopLeftRadius, c.borderTopRightRadius, c.borderBottomRightRadius, c.borderBottomLeftRadius].map(f), k = (v, X, Y) => (v ? `a${n(v)} ${n(v)} 0 0 1 ${n(X)} ${n(Y)}` : "");
      d += `M${n(x + p)} ${n(y)}h${n(w - p - q)}${k(q, q, q)}v${n(h - q - r)}${k(r, -r, r)}h${n(-(w - r - s))}${k(s, -s, -s)}v${n(-(h - s - p))}${k(p, p, -p)}z`;
    }
    if (d !== cutKey) { cutKey = d; plate.style.clipPath = d ? `path("${d}")` : "inset(50%)"; }
  };
  // Verschiebt sich etwas in einer Karte mit eigenem Rollbereich, zieht die Schablone nach
  W.document?.addEventListener("scroll", (e) => { if (e.target !== document) stamp(); }, { capture: true, passive: true });
  let ice = [], iceKey = "", iceUrl, iceT = []; const icy = (els) => { for (const e of ice) if (!els?.includes(e)) for (const k of ["--ha-frost-f", "--ha-ice"]) e.style.removeProperty(k); ice = els || []; for (const e of ice) if (e.style.getPropertyValue("--ha-ice") !== "on") { e.style.setProperty("--ha-ice", "on"); e.style.setProperty("--ha-frost-f", "none"); } if (!els) { plate?.remove(); plate = undefined; } };
  /** Ebene in die Ansicht legen, direkt über den Hintergrund. */
  const lay = (els, url) => {
    if (!url) { plate?.remove(); plate = undefined; return icy(els); } const v = els.at(-1); if (!v?.shadowRoot) return icy();
    if (!plate) { plate = document.createElement("div"); plate.setAttribute("aria-hidden", "true"); plate.style.cssText = "position:absolute;z-index:-1;inset:0;pointer-events:none;clip-path:inset(50%)"; cutKey = ""; const i = document.createElement("img"); i.alt = ""; i.style.cssText = "position:fixed;left:0;top:0;width:100%;height:100%;max-width:none;will-change:transform"; plate.append(i); }
    if (plate.firstChild.src !== url) plate.firstChild.src = url; if (plate.parentNode !== v.shadowRoot) v.shadowRoot.append(plate);
    native = []; const go = (r, k) => { if (k < 14) for (const e of r.querySelectorAll("*")) { const t = e.localName; if (t === "ha-card") native.push(e); else if (t === "hui-card" || t === "hui-section" || t === "hui-grid-section") see(e); if (e.shadowRoot && !sels.has(e.shadowRoot)) go(e.shadowRoot, k + 1); } }; go(v.shadowRoot, 0); see(v); icy(els); cut();
  };
  const chill = async (src, blur, w, h) => {
    const im = new Image(); im.src = src; await im.decode(); const s = Math.min(1, Math.max(0.2, 4 / blur)), p = Math.ceil(blur * 3), k = Math.max(w / im.naturalWidth, h / im.naturalHeight), dw = im.naturalWidth * k, dh = im.naturalHeight * k, x = (w - dw) / 2, y = (h - dh) / 2;
    const C = (a, b) => { const c = document.createElement("canvas"); c.width = Math.ceil(a * s); c.height = Math.ceil(b * s); return [c, c.getContext("2d")]; }, [a, A] = C(w + 2 * p, h + 2 * p), [o, O] = C(w, h); A.imageSmoothingQuality = "high"; A.scale(s, s);
    A.drawImage(im, x, y, dw + 2 * p, dh + 2 * p); A.drawImage(im, x + p, y + p, dw, dh); O.filter = `blur(${blur * s}px)`; O.drawImage(a, -p * s, -p * s); return new Promise((r, n) => o.toBlob((q) => (q ? r(URL.createObjectURL(q)) : n()), "image/webp", 0.95));
  };
  const views = () => find(document.querySelector("home-assistant")?.shadowRoot);
  const frost = async () => {
    if (!W.document?.querySelector || !CHROMIUM) return; const n = now(), all = views(), els = all.filter((e) => VIEW.test(e.tagName)), back = all.filter((e) => e.tagName === "HUI-VIEW-BACKGROUND").pop(); if (back) watch(back);
    let off; try { off = W.localStorage.getItem("ha-frost") === "off"; } catch (e) { /* gesperrt */ } if (!n.style.startsWith("frosted") || !els.length || !back || off) { iceKey = ""; return icy(); }
    const c = getComputedStyle(back), d = document.documentElement, w = d.clientWidth, h = d.clientHeight, i = c.backgroundImage, src = /^url\("([^"]+)"\)$/.exec(i)?.[1], key = [i, c.backgroundSize, c.opacity, c.display, n.blur, w, h].join("|"); if (key === iceKey) return iceUrl !== undefined ? lay(els, iceUrl) : icy();
    // Farbe oder Verlauf sehen unscharf genauso aus wie scharf, dort genügt es, die Unschärfe wegzulassen
    const r = back.getBoundingClientRect(), whole = c.backgroundAttachment === "fixed" || (c.position === "fixed" && r.width >= w - 1 && r.height >= h - 1); let url; iceKey = key;
    if (c.display === "none" || c.opacity !== "1") url = undefined; else if (!i.includes("url(")) url = "";
    else if (whole && src && c.backgroundSize === "cover" && c.backgroundPosition === "50% 50%") { try { url = await chill(src, n.blur, w, h); if (iceKey !== key) return URL.revokeObjectURL(url); } catch (e) { /* fremder Server oder Bild fehlt: echte Unschärfe */ } }
    const old = iceUrl; iceUrl = url; const v = views().filter((e) => VIEW.test(e.tagName)); if (url === undefined) icy(); else lay(v, url); if (old) setTimeout(() => URL.revokeObjectURL(old), 3000);
  };
  // Wechselt das Bild, zieht das Glas sofort nach
  let eye, seen0; const watch = (e) => { if (e === seen0) return; seen0 = e; eye?.disconnect(); eye = new MutationObserver(() => { clearTimeout(iceT[1]); iceT[1] = setTimeout(frost, 30); }); eye.observe(e, { attributes: true }); };
  const freeze = () => { iceT.forEach(clearTimeout); iceT = [0, 120, 500, 1500, 4000, 9000].map((t) => setTimeout(frost, t)); };
  W.addEventListener?.("resize", () => { clearTimeout(iceT[0]); iceT[0] = setTimeout(frost, 250); });
  // Nach dem Bearbeiten baut Home Assistant die Ansicht neu auf
  if (W.document) setInterval(() => { if (!document.hidden) frost(); }, 20000);
  let pt; const repaint = () => { freeze(); clearTimeout(pt); pt = setTimeout(() => { paint(); if (chosen()) pt = setTimeout(paint, 1200); }, 80); };
  const all = new Set(), ping = () => { repaint(); W.dispatchEvent?.(new Event("ha-design")); for (const r of all) { const f = r.deref(); f ? f._haDesign?.() : all.delete(r); } };
  const set = (d, x) => { prior?.set?.(d, x); const o = JSON.stringify(live[d]); if (x) live[d] = x; else delete live[d]; if (!o !== !x) paint(); if (o !== JSON.stringify(live[d])) ping(); };
  /** Fenster von Home Assistant: die Seite selbst oder, bei Apps in der Seitenleiste, die Seite darüber. */
  const host = () => { for (const w of [W, W.parent, W.top]) try { if (w?.document?.querySelector("home-assistant")) return w; } catch (e) { /* fremde Adresse */ } return null; };
  /** Zuletzt zentral getroffene Wahl, für Apps ohne eigenes Dashboard. */
  const latest = () => Object.values(ud || {}).filter((x) => x?.central).sort((a, b) => (b.t || 0) - (a.t || 0))[0] || null;
  if (W.document) (function sub(n) { const c = host()?.document.querySelector("home-assistant")?.hass?.connection; if (!c) return n < 60 && setTimeout(sub, 500, n + 1); c.subscribeMessage((m) => { if (!W.document) return; ud = m.value || {}; W.dispatchEvent(new Event("ha-design-store")); ping(); }, { type: "frontend/subscribe_user_data", key: "hc_glass" }).then((un) => { if (host() !== W) W.addEventListener("pagehide", () => un?.(), { once: true }); }).catch(() => {}); })(0);
  W.addEventListener?.("location-changed", () => setTimeout(ping, 60));
  // Standard: flach in den Farben von Bubble Card, sonst denen des Themes
  const FACE = "var(--bubble-button-main-background-color,var(--bubble-main-background-color,var(--background-color-2,var(--secondary-background-color,var(--card-background-color,#282828)))))", KNOB = "var(--bubble-sub-button-background-color,var(--bubble-icon-background-color,var(--bubble-secondary-background-color,var(--card-background-color,var(--ha-card-background,#1c1c1c)))))";
  const flat = (o) => (o.box ? `${o.box}{background:${FACE}!important;border:0!important;box-shadow:none!important;-webkit-backdrop-filter:var(--ha-card-backdrop-filter,none)!important;backdrop-filter:var(--ha-card-backdrop-filter,none)!important}` : "") + (o.btn ? `${o.btn}{background:${KNOB}!important}` : "");
  /** Regeln je Karte. o: box Flächen, btn ruhige Knöpfe, on aktive Knöpfe, ico Symbolkreise, fill Reglerstand, color Farbe, extra(style). */
  function css(d, o = {}) {
    const n = norm(d), s = n.style; if (s === "none") return flat(o) + (o.extra?.(s, n) || ""); const V = vars(n); let r = `:host{${Object.entries(V).map(([k, v]) => `${k}:${v}`).join(";")};color:var(--primary-text-color)}`;
    const L = bright(s), G = glass(s), a = n.alpha, C = `var(--ha-c,${o.color || (s === "glow" ? "#fff" : "transparent")})`, mix = (c, p) => `color-mix(in srgb,${c} ${p}%,transparent)`, I = "var(--primary-text-color)", imp = "!important";
    // Milchglas-Kante und Schimmer wie in Rondo
    const rim = L ? "inset 0 1px 0 rgba(255,255,255,.95),inset 0 0 0 1px rgba(20,30,50,.05),0 1px 5px rgba(30,40,60,.07)" : `inset 0 1px 0 rgba(255,255,255,.15),inset 0 0 0 1px ${mix(I, 7)}`, sheen = L ? `linear-gradient(160deg,rgba(255,255,255,.6),transparent 55%,${mix(I, 4)})` : `linear-gradient(160deg,${mix(I, 8)},${mix(I, 1.5)} 55%,${mix(I, 4)})`;
    const face = s === "dark" ? P.dark[0] : s === "light" ? "#fff" : `rgba(16,18,25,${a})`, shine = `radial-gradient(150px 90px at 24px 24px,${mix(C, 26)},transparent),radial-gradient(60% 70% at 100% 100%,${mix(C, 14)},transparent),${sheen},${face}`;
    const area = { dark: [shine, rim], light: [shine, rim], frosted: [V["--ha-card-background"], "none"], frosted_light: [V["--ha-card-background"], "none"], liquid: [GLASS.face(a), GLASS.rim], glow: [`radial-gradient(600px 220px at 0 0,${mix(C, 34)},transparent 65%),linear-gradient(135deg,${mix(C, 16)},${mix(C, 8)}),${face}`, `inset 0 0 0 1px ${mix(C, 30)},0 0 16px ${mix(C, 16)}`] }[s];
    if (o.solid) r += `${o.solid}{background:var(--ha-card-background)${imp};color:var(--primary-text-color)${imp}}`;
    if (o.box && area) r += `${o.box}{background:${area[0]}${imp};box-shadow:${area[1]}${imp};border:0${imp};-webkit-backdrop-filter:${V["--ha-card-backdrop-filter"]}${imp};backdrop-filter:${s === "liquid" ? `var(--ha-lens,${V["--ha-card-backdrop-filter"]})` : V["--ha-card-backdrop-filter"]}${imp}${s === "liquid" ? ";text-shadow:" + GLASS.ink : ""}}`;
    if (o.btn && area) r += `${o.btn}{background:${V["--bubble-sub-button-background-color"]}${imp}}`;
    if (o.ico && o.color && s !== "mirror") r += `${o.ico}{background:color-mix(in srgb,${C} 22%,${s === "oled" ? "#1c1d21" : V["--bubble-sub-button-background-color"]})${imp}}`;
    if (s === "mirror" && o.box) r += `${o.box}{border:0!important;box-shadow:inset 0 0 0 1px ${P[s][4]}!important}`;
    // Fenster wie in Rondo: Glas scheint durch, OLED und Spiegel sind reines Schwarz
    const pane = s === "frosted" ? [`rgba(22,24,28,${a})`, `blur(${n.blur}px)`, "none"] : s === "frosted_light" ? [`rgba(255,255,255,${Math.max(0.45, a)})`, `blur(${n.blur}px)`, "none"] : s === "liquid" ? [`linear-gradient(135deg,rgba(255,255,255,.1),transparent 45%),rgba(16,18,24,.55)`, "blur(30px) saturate(1.6)", GLASS.rim] : G ? [`${sheen},rgba(14,16,22,.74)`, "blur(34px) saturate(1.4)", rim] : s === "dark" || s === "light" ? [`${sheen},${L ? "#f1f3f6" : "#0f1013"}`, "none", `${rim},0 20px 60px rgba(0,0,0,.5)`] : ["#000", "none", "none"];
    r += `dialog{${FROST.off};background:${pane[0]}${imp};-webkit-backdrop-filter:${pane[1]};backdrop-filter:${pane[1]};box-shadow:${pane[2]}}`; if (s.startsWith("frosted")) r += `dialog::backdrop{background:rgba(0,0,0,.2)${imp}}`;
    // OLED: flach und rahmenlos. Nur was eingeschaltet ist, bekommt eine Fläche.
    if (s === "oled") { if (o.box) r += `${o.box}{background:none!important;box-shadow:none!important;border:0!important}`; if (o.btn) r += `${o.btn}{background:none!important;box-shadow:none!important}`; }
    if (s === "mirror") { const c = o.color || "currentColor"; if (o.box) r += `${o.box}{background:none!important}`; if (o.ico) r += `${o.ico}{background:none!important}`; if (o.btn) r += `${o.btn}{background:none!important;box-shadow:inset 0 0 0 1px #34363c!important}`; if (o.on) r += `${o.on}{background:none!important;color:${c}!important;box-shadow:inset 0 0 0 1.5px ${c}!important}`; if (o.fill) r += `${o.fill}{background:linear-gradient(90deg,transparent,color-mix(in srgb,${o.fillColor || c} 26%,transparent))!important;box-shadow:inset 0 -2px 0 ${o.fillColor || c}!important}`; }
    return r + (o.extra?.(s, n) || "");
  }
  // Lichtbrechung am Rand: Verschiebungskarte passend zur Größe der Fläche. Das kann nur Chromium, sonst bleibt klares Glas ohne Verzerrung.
  const maps = new Map();
  function bend(w, h, r) {
    const key = `${w}x${h}x${r}`; if (maps.has(key)) return maps.get(key); if (maps.size > 80) maps.delete(maps.keys().next().value);
    const box = `x="0" y="0" height="${h}" width="${w}"`, e = 4, k = 100, c = 3, svg = (x) => "data:image/svg+xml;utf8," + encodeURIComponent(`<svg height="${h}" width="${w}" viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">${x}</svg>`), p = (n) => [Math.ceil((r / n) * 15), Math.floor(100 - (r / n) * 15)], [y1, y2] = p(h), [x1, x2] = p(w);
    const map = svg(`<style>.m{mix-blend-mode:screen}</style><defs><linearGradient id="Y" x1="0" x2="0" y1="${y1}%" y2="${y2}%"><stop offset="0%" stop-color="#0F0"/><stop offset="100%" stop-color="#000"/></linearGradient><linearGradient id="X" x1="${x1}%" x2="${x2}%" y1="0" y2="0"><stop offset="0%" stop-color="#F00"/><stop offset="100%" stop-color="#000"/></linearGradient></defs><rect ${box} fill="#808080"/><g filter="blur(2px)"><rect ${box} fill="#000080"/><rect ${box} fill="url(#Y)" class="m"/><rect ${box} fill="url(#X)" class="m"/><rect x="${e}" y="${e}" height="${h - 2 * e}" width="${w - 2 * e}" fill="#808080" rx="${r}" ry="${r}" filter="blur(${e}px)"/></g>`);
    const ch = (n, i) => `<feDisplacementMap in="SourceGraphic" in2="map" scale="${k + c * n}" xChannelSelector="R" yChannelSelector="G"/><feColorMatrix type="matrix" values="${[0, 1, 2].map((j) => (j === i ? [0, 1, 2, 3, 4].map((q) => (q === i ? 1 : 0)).join(" ") : "0 0 0 0 0")).join(" ")} 0 0 0 1 0" result="c${i}"/>`;
    const url = svg(`<defs><filter id="g" color-interpolation-filters="sRGB"><feImage ${box} href="${map}" result="map"/>${ch(2, 0)}${ch(1, 1)}${ch(0, 2)}<feBlend in="c0" in2="c1" mode="screen"/><feBlend in2="c2" mode="screen"/></filter></defs>`) + "#g";
    maps.set(key, url); return url;
  }
  // Lichtbrechung kostet Leistung. Ruckelt ein Gerät damit, bleibt dort klares Glas ohne Verzerrung (localStorage „ha-lens“: on, off, slow).
  const mem = (v) => { try { if (v) W.localStorage.setItem("ha-lens", v); return W.localStorage.getItem("ha-lens"); } catch (e) { return v; } };
  let strong = mem() !== "off" && mem() !== "slow", probed = false; const benders = new Set();
  const probe = () => {
    if (probed || mem() === "on" || !W.requestAnimationFrame) return; probed = true;
    setTimeout(() => { let n = 0; const t = performance.now(), f = () => { if (document.hidden) { probed = false; return; } n++; const d = performance.now() - t; if (d < 3000) requestAnimationFrame(f); else if (n / d * 1000 < 24) { strong = false; mem("slow"); for (const k of benders) k(); } }; if (document.hidden) probed = false; else requestAnimationFrame(f); }, 2500);
  };
  /** Flächen (sel) im root mit der Lichtbrechung versorgen, solange on() gilt. Gibt eine Funktion zum Auffrischen zurück. */
  function lens(root, sel, on) {
    if (!CHROMIUM || !root || !sel || !W.ResizeObserver) return () => {}; let t = 0, mo, seen = new WeakMap();
    const run = () => {
      t = 0; const act = strong && on(), els = root.querySelectorAll(sel);
      if (!act) { if (mo) { mo.disconnect(); mo = undefined; ro.disconnect(); seen = new WeakMap(); for (const e of els) e.style.removeProperty("--ha-lens"); } return; }
      probe(); if (!mo) { mo = new MutationObserver(kick); mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ["style", "class"] }); }
      for (const e of els) {
        const w = Math.round(e.offsetWidth), h = Math.round(e.offsetHeight); if (!seen.has(e)) { seen.set(e, ""); ro.observe(e); } if (w < 24 || h < 24 || w * h > 120000) { if (e.style.getPropertyValue("--ha-lens")) e.style.removeProperty("--ha-lens"); continue; }
        const r = Math.round(Math.min(parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0, h / 2, w / 2)), k = `${w}x${h}x${r}`; if (seen.get(e) === k && e.style.getPropertyValue("--ha-lens")) continue;
        seen.set(e, k); e.style.setProperty("--ha-lens", `${GLASS.blur(now().blur)} url("${bend(w, h, r)}")`);
      }
    }, kick = () => { if (!t) t = setTimeout(run, 60); }, ro = new ResizeObserver(kick);
    benders.add(kick); kick(); return kick;
  }
  /** Karte anschließen: el braucht einen Shadow Root. get liefert die eigene Wahl der Karte oder „auto“. */
  function attach(el, get, o = {}) {
    const root = o.root || el.shadowRoot, sh = root && new CSSStyleSheet(); let last, keys = [], cur; if (root) root.adoptedStyleSheets = [...root.adoptedStyleSheets, sh]; const bent = lens(root, o.box, () => cur === "liquid"); pane(root, o.box);
    const f = () => { const own = get?.(), n = own && own !== "auto" && LIST.includes(own) ? { ...now(), style: own } : now(), k = JSON.stringify(n); if (k === last) return; last = k; cur = n.style; bent(); if (sh) sh.replaceSync(css(n, o)); else { for (const x of keys) el.style.removeProperty(x); const V = vars(n); keys = Object.keys(V); for (const x of keys) el.style.setProperty(x, V[x]); } el.dataset.design = n.style; o.changed?.(n.style); }, sc = el.setConfig;
    // Attribute darf ein Element erst nach dem Erzeugen bekommen. Eine Änderung im Karten-Editor wirkt sofort.
    if (sc) el.setConfig = function (c) { const x = sc.call(this, c); queueMicrotask(f); return x; };
    el._haDesign = f; all.add(new WeakRef(el)); queueMicrotask(f); return f;
  }
  const lang = (l) => (String(l || W.document?.documentElement.lang || "de").startsWith("de") ? "de" : "en"), options = (l) => ["auto", ...LIST.slice(1)].map((value) => ({ value, label: NAMES[lang(l)][value] })), field = (l) => ({ name: "design", selector: { select: { mode: "dropdown", options: options(l) } } });
  return (W.__haDesign = { v: 5, FROST, pane, LIST, NAMES, vars, bg, css, now, set, stored, save, fallback, attach, options, field, glass, bright, norm, lens, GLASS, latest, host, background: picture });
})();
// <<< ha-design

const CSS = `
:host{display:block;min-width:0;--a:var(--paketdienste-color,#35d0c0);--t:var(--primary-text-color,#f2f3f5);--t2:var(--secondary-text-color,#a2a5ab);--s1:color-mix(in srgb,var(--t) 8%,transparent);--s2:color-mix(in srgb,var(--t) 14%,transparent);--solid:var(--card-background-color,#1c1d21);color:var(--t);font-family:var(--ha-font-family-body,var(--paper-font-body1_-_font-family,system-ui,sans-serif));font-size:15px;line-height:1.3;-webkit-tap-highlight-color:transparent}
*{box-sizing:border-box}[hidden]{display:none!important}button,input,select{font:inherit;color:inherit}button{border:0;background:none;padding:0;cursor:pointer;text-align:left;touch-action:manipulation}
:is(button,a,input,select):focus-visible{outline:2px solid var(--a);outline-offset:2px}svg{flex:none;display:block}b{font-weight:600}small{font-size:13px;color:var(--t2)}
.tx{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}.tx>*{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lg{position:relative;flex:none;width:var(--s,46px);height:var(--s,46px);border-radius:50%;display:grid;place-items:center;background:var(--c);color:#111;font-weight:700;font-size:calc(var(--s,46px)*.3)}.lg img{position:absolute;inset:0;width:100%;height:100%;border-radius:50%;object-fit:cover;background:radial-gradient(closest-side,#fff 92%,transparent 94%)}.lg:has(>img){background:none}.lg>.lg{position:absolute;right:-4px;bottom:-4px;--s:20px!important}.lg:has(>.lg)>img{-webkit-mask:radial-gradient(circle at calc(100% - 6px) calc(100% - 6px),transparent 11.5px,#000 12px);mask:radial-gradient(circle at calc(100% - 6px) calc(100% - 6px),transparent 11.5px,#000 12px)}
.tile{position:relative;overflow:hidden;display:flex;align-items:center;gap:10px;width:100%;min-height:50px;margin:3px 0;padding:6px 12px 6px 6px;border-radius:var(--bubble-button-border-radius,var(--bubble-border-radius,28px));background:var(--bubble-button-main-background-color,var(--bubble-main-background-color,var(--background-color-2,var(--secondary-background-color,var(--card-background-color,var(--s1))))));-webkit-backdrop-filter:var(--ha-card-backdrop-filter,none);backdrop-filter:var(--ha-card-backdrop-filter,none)}.tile .ib{width:38px;height:38px}.tile .ib svg{width:22px;height:22px}.tile .tx b{font-size:13px;font-weight:600}.tile .tx small{font-size:12px}.tile .num{min-width:26px;height:26px;font-size:12px}.tile>*{position:relative}.fill{position:absolute!important;left:0;top:0;bottom:0;background:color-mix(in srgb,var(--c) 24%,transparent);transition:width .6s}
.stack{display:flex;flex:none}.stack .lg+.lg{margin-left:-12px}.stack .lg:not(:last-child){-webkit-mask:radial-gradient(circle at calc(150% - 12px) 50%,transparent calc(var(--s)/2 + 1.5px),#000 calc(var(--s)/2 + 2px));mask:radial-gradient(circle at calc(150% - 12px) 50%,transparent calc(var(--s)/2 + 1.5px),#000 calc(var(--s)/2 + 2px))}
.ib{width:44px;height:44px;border-radius:50%;flex:none;display:grid;place-items:center;background:var(--s2)}.ib.a{background:color-mix(in srgb,var(--a) 20%,transparent);color:var(--a)}
.num{min-width:28px;height:28px;border-radius:14px;padding:0 9px;display:grid;place-items:center;font-weight:700;font-size:14px;background:var(--a);color:#0d1213;flex:none}.num.q{background:var(--s2);color:inherit}
.pop{display:flex;flex-direction:column;gap:10px;padding:4px}.sec{display:flex;justify-content:space-between;align-items:baseline;padding:8px 6px 0}
.map{border-radius:26px;overflow:hidden;height:250px;isolation:isolate}.map>*{display:block;height:100%;--ha-card-border-radius:26px;--ha-card-border-width:0}
.box{background:var(--s1);border-radius:26px;padding:12px;display:flex;flex-direction:column;gap:8px}
.axis{position:relative}.hrs{display:flex;color:var(--t2);font-size:12px;padding-bottom:6px}.hrs span{flex:1}.now{position:absolute;top:20px;bottom:0;width:2px;border-radius:2px;background:#ff5d5d;pointer-events:none}
.lane{position:relative;display:block;width:100%;height:56px;border-radius:26px;margin-bottom:4px}.lane i{position:absolute;top:2px;bottom:2px;border-radius:26px;background:color-mix(in srgb,var(--c) 30%,transparent)}.lane>span{position:absolute;top:6px;display:flex;align-items:center;gap:9px;max-width:100%;padding:0 10px 0 5px}.lane .lg{--s:44px}
.row{display:flex;align-items:center;gap:12px;width:100%;padding:6px 14px 6px 6px;border-radius:29px;background:var(--s1)}.row.in{background:none;padding:0 4px 0 0}.rt{display:flex;flex-direction:column;text-align:right;white-space:nowrap;font-size:14px}.hi{color:color-mix(in srgb,var(--a) 68%,var(--t))!important}.warn{color:color-mix(in srgb,#ffa033 72%,var(--t))!important}
.item{background:var(--s1);border-radius:29px}.item>.row{background:none}.det{padding:6px 14px 14px;display:flex;flex-direction:column;gap:12px}
.bars{display:flex;gap:5px}.bars i{height:5px;flex:1;border-radius:3px;background:var(--s2)}.bars .on{background:var(--c)}
.step{display:flex;gap:12px;position:relative;padding-bottom:13px}.step:last-child{padding-bottom:0}.step:not(:last-child)::before{content:"";position:absolute;left:18px;top:38px;bottom:0;width:2px;background:var(--s2)}.step .ib{width:38px;height:38px;background:color-mix(in srgb,var(--a) 18%,transparent);color:var(--a)}.step.now_ .ib{background:var(--a);color:#0d1213}.step.exp .ib{background:var(--s2);color:var(--t2)}.step .tx>*{white-space:normal}
.act{display:flex;gap:8px;flex-wrap:wrap}.bt{flex:1;min-width:0;min-height:44px;border-radius:22px;padding:0 16px;display:flex;align-items:center;justify-content:center;gap:8px;font-weight:600;font-size:14px;background:var(--s2);color:inherit;text-decoration:none;white-space:nowrap}.bt.p{background:var(--a);color:#0d1213}
form{display:flex;flex-direction:column;gap:9px}input,select{width:100%;min-height:46px;border:0;border-radius:23px;padding:0 16px;background:var(--s2)}option{color:#111;background:#fff}
.note{border-radius:22px;padding:11px 16px;background:color-mix(in srgb,#ffb057 20%,transparent)}.nr{overflow-wrap:anywhere}
.week{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;width:100%}.week>span{border-radius:22px;background:var(--s1);padding:10px 0 9px;display:flex;flex-direction:column;align-items:center;gap:3px;min-height:140px}.week .td{background:var(--a);color:#0d1213}.week .td small{color:inherit}.week .lg{--s:34px;margin-top:3px}.week b{font-size:18px}
dialog{border:0;border-radius:32px;padding:14px;background:color-mix(in srgb,var(--solid) 96%,var(--t));color:var(--t);width:min(520px,calc(100vw - 20px));max-height:min(88vh,900px);overflow-y:auto}dialog::backdrop{background:rgba(0,0,0,.6)}.hd{display:flex;align-items:center;gap:11px;padding:0 4px 8px}
@media (prefers-reduced-motion:reduce){.fill{transition:none}}`;

class PaketdiensteCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${CSS}</style><div id="main"></div>`;
    this._main = this.shadowRoot.getElementById("main");
    HA_DESIGN.attach(this, () => this._config?.design, { box: ".tile,.box,.row:not(.in),.item,.week>span:not(.td)", btn: ".ib:not(.a),.num.q,.bt:not(.p)", on: ".num:not(.q),.bt.p", ico: ".ib.a", fill: ".fill", fillColor: "var(--c)", color: "var(--a)", extra: () => ".tile{--ha-c:var(--c,var(--a))}" });
    this.shadowRoot.addEventListener("click", (e) => this._click(e));
    this.shadowRoot.addEventListener("submit", (e) => this._submit(e));
    // Fehlende Logos: Bild weg, das Kürzel darunter bleibt.
    this.shadowRoot.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.remove(); }, true);
  }

  static getStubConfig() { return { mode: "tile" }; }
  static getConfigForm() {
    const L = (document.documentElement.lang || "de").startsWith("de") ? DE : EN;
    return {
      schema: [
        { name: "mode", selector: { select: { mode: "dropdown", options: Object.entries(L.modes).map(([value, label]) => ({ value, label })) } } },
        { name: "navigation_path", selector: { text: {} } },
        { name: "entity", selector: { entity: { filter: { integration: "paketdienste", domain: "sensor" } } } },
        HA_DESIGN.field(),
      ],
      computeLabel: (s) => ({ design: "Design", mode: L.mode, navigation_path: L.path, entity: L.entity })[s.name],
    };
  }

  setConfig(config) {
    if (config.mode && !DE.modes[config.mode]) throw new Error(`mode: ${Object.keys(DE.modes).join(", ")}`);
    this._config = { mode: "tile", ...config };
    this._last = undefined;
    this._render();
  }
  getCardSize() { return this._config?.mode === "tile" ? 1 : this._config?.mode === "calendar" ? 3 : 10; }
  getGridOptions() { return this._config?.mode === "tile" ? { columns: 12, rows: 1, min_columns: 6 } : { columns: this._config?.mode === "calendar" ? 12 : "full" }; }

  set hass(hass) {
    this._hass = hass;
    this._L = (hass.language || hass.locale?.language || "de").startsWith("de") ? DE : EN;
    if (this._mapCard) this._mapCard.hass = hass;
    this._render();
  }
  connectedCallback() { this._timer = setInterval(() => { this._last = undefined; this._render(); }, 60000); }
  disconnectedCallback() { clearInterval(this._timer); }

  _state() {
    const states = this._hass.states;
    if (this._config.entity) return states[this._config.entity];
    if (!states[this._found]?.attributes.paketdienste) this._found = Object.keys(states).find((id) => id.startsWith("sensor.") && states[id].attributes.paketdienste);
    return states[this._found];
  }

  _render() {
    if (!this._hass || !this._config) return;
    const state = this._state();
    if (state === this._last) return;
    // Wer gerade tippt, soll seinen Text behalten.
    if (this._typing && state) { this._stale = true; return; }
    this._last = state;
    const ps = state?.attributes.parcels || [];
    this._all = ps;
    this._open = ps.filter((p) => p.status !== "delivered");
    const mode = this._config.mode;
    if (mode === "popup") this._paint(this._main, state);
    else {
      this._main.innerHTML = state && state.state !== "unavailable" ? (mode === "tile" ? this._tile() : this._week()) : `<div class="tile"><span class="ib">${icon("box", 24)}</span><span class="tx"><b>${this._L.missing}</b></span></div>`;
      const dialog = this.shadowRoot.querySelector("dialog");
      if (dialog?.open) this._paint(dialog.querySelector(".body"), state);
    }
  }

  // --- Texte ---
  _time(v) { return new Date(v).toLocaleTimeString(this._L === DE ? "de-DE" : "en-GB", { hour: "2-digit", minute: "2-digit" }); }
  _day(d, lower) {
    const L = this._L, diff = Math.round((plus(d, 0) - plus(new Date(), 0)) / 864e5);
    if (diff === 0) return lower ? L.dToday : L.today;
    if (diff === 1) return lower ? L.dTomorrow : L.tomorrow;
    return d.toLocaleDateString(L === DE ? "de-DE" : "en-GB", { weekday: "short", day: "numeric", month: "short" });
  }
  _window(p) { return p.exact ? [p.planned_from, p.planned_to].filter(Boolean).map((x) => this._time(x)).join(" – ") : this._L.during; }
  _stops(p) { return p.stops == null ? "" : p.next_stop ? this._L.nextStop : this._L.stops(p.stops, p.stops_min); }
  _when(p, lower) {
    const L = this._L;
    if (p.status === "at_pickup_point") return p.pickup_until ? L.until(this._day(parseDay(p.pickup_until), true)) : L.status.at_pickup_point;
    if (p.status === "delivered") return p.delivered_at ? this._day(new Date(p.delivered_at), lower) : L.delivered;
    if (!p.planned_from) return L.nodate;
    const a = new Date(p.planned_from), b = new Date(p.planned_to ?? p.planned_from);
    if (dayKey(a) === dayKey(b)) return this._day(a, lower);
    const f = (d) => d.toLocaleDateString(L === DE ? "de-DE" : "en-GB", { day: "numeric", month: "numeric" });
    return `${f(a)} – ${f(b)}`;
  }
  _logo(p, size, shop = true) {
    const one = (slug, name, c, inner = "") => `<span class="lg" style="--c:${color(c)}${size && inner !== null ? `;--s:${size}px` : ""}"><span>${esc((name || "?").slice(0, 3))}</span>${slug ? `<img alt="${esc(name)}" src="${LOGO}${encodeURIComponent(slug)}">` : ""}${inner || ""}</span>`;
    return one(p.carrier, p.carrier_name, p.color, shop && p.shop ? one(p.shop, p.shop_name, null, null) : "");
  }

  // --- Kachel ---
  _tile() {
    const L = this._L, open = this._open, today = open.filter((p) => p.today), pick = open.filter((p) => p.status === "at_pickup_point");
    if (!open.length) return `<button class="tile" data-act="open"><span class="ib a">${icon("box", 24)}</span><span class="tx"><b>${L.none}</b><small>${L.noneSub}</small></span></button>`;
    const first = today[0] || open[0];
    let title, sub = [];
    if (today.length) {
      title = today.length === 1 ? L.comes(first.carrier_name) : L.come(today.length);
      const timed = today.filter((p) => p.exact);
      if (timed.length) sub.push(today.length === 1 ? this._window(first) : L.from(this._time(timed.map((p) => p.planned_from).sort()[0])));
      else if (!today.some((p) => p.stops != null)) sub.push(L.during);
      const near = today.filter((p) => p.stops != null).sort((a, b) => a.stops - b.stops)[0];
      if (near) sub.push(this._stops(near));
      if (pick.length) sub.push(L.pick(pick.length));
    } else if (pick.length) {
      title = L.ready(pick.length);
      sub = [pick[0].pickup_point, pick[0].pickup_until && this._when(pick[0])];
    } else {
      title = L.onway(open.length);
      const next = open.find((p) => p.planned_from);
      sub = [next ? L.next(this._when(next, true)) : L.nodate];
    }
    const seen = new Set(), logos = open.filter((p) => !seen.has(p.carrier) && seen.add(p.carrier)).slice(0, 3);
    return `<button class="tile" data-act="open" style="--c:${color(first.color)}"><i class="fill" style="width:${today.length || !pick.length ? Number(first.progress) || 0 : 0}%"></i><span class="stack">${logos.map((p) => this._logo(p, 38, false)).join("")}</span><span class="tx"><b>${esc(title)}</b><small>${esc(sub.filter(Boolean).join(" · "))}</small></span><span class="num ${today.length || pick.length ? "" : "q"}">${open.length}</span></button>`;
  }

  // --- Woche ---
  _week() {
    const now = new Date(), by = {};
    for (const p of this._open) {
      const key = p.status === "at_pickup_point" ? dayKey(now) : p.planned_to && dayKey(new Date(p.planned_to));
      if (key) (by[key] ||= []).push(p);
    }
    return `<button class="week" data-act="open" aria-label="${this._L.parcels}">${[...Array(7).keys()].map((n) => {
      const d = plus(now, n), list = by[dayKey(d)] || [];
      return `<span class="${n ? "" : "td"}"><small>${d.toLocaleDateString(this._L === DE ? "de-DE" : "en-GB", { weekday: "short" })}</small><b>${d.getDate()}</b>${list.slice(0, 3).map((p) => this._logo(p, 34, false)).join("")}${list.length > 3 ? `<small>+${list.length - 3}</small>` : ""}</span>`;
    }).join("")}</button>`;
  }

  // --- Pop-up ---
  _paint(root, state) {
    const L = this._L;
    this._root = root;
    if (!state) { root.innerHTML = `<div class="note">${L.missing}</div>`; return; }
    if (!root.querySelector(".pop")) root.innerHTML = `<div class="pop"><div class="map" hidden></div><div class="list"></div></div>`;
    this._map(root.querySelector(".map"));
    const list = root.querySelector(".list");
    list.className = "list pop";
    list.style.padding = "0";
    const open = this._open, err = state.attributes.mail_error, now = new Date();
    const same = (p, d) => p.planned_from && p.status !== "at_pickup_point" && dayKey(new Date(p.planned_from)) === dayKey(d) && dayKey(new Date(p.planned_to)) === dayKey(d);
    const tomorrow = plus(now, 1), t0 = open.filter((p) => same(p, now)), t1 = open.filter((p) => same(p, tomorrow));
    const pick = open.filter((p) => p.status === "at_pickup_point"), rest = open.filter((p) => ![...t0, ...t1, ...pick].includes(p)), done = this._all.filter((p) => p.status === "delivered");
    const head = (a, b = "") => `<div class="sec"><b>${a}</b><small>${b}</small></div>`;
    const long = (d) => d.toLocaleDateString(L === DE ? "de-DE" : "en-GB", { weekday: "long", day: "numeric", month: "long" });
    let h = err ? `<div class="note">${err === "auth" ? L.mailAuth : L.mailConn}</div>` : "";
    if (t0.length) h += head(L.today, `${this._time(now)} ${L.clock}`) + this._beam(t0, now);
    if (pick.length) h += head(L.pickup) + pick.map((p) => this._item(p)).join("");
    if (t1.length) h += head(L.tomorrow, long(tomorrow)) + (t1.some((p) => p.exact) ? this._beam(t1) : t1.map((p) => this._item(p)).join(""));
    if (rest.length) h += head(t0.length || t1.length || pick.length ? L.later : L.status.in_transit) + rest.map((p) => this._item(p)).join("");
    if (!open.length) h += `<div class="row"><span class="ib a">${icon("box", 24)}</span><span class="tx"><b>${L.none}</b><small>${L.noneSub}</small></span></div>`;
    if (this._adding) h += `<form class="box" data-form="add"><input name="tracking_number" required minlength="8" autocomplete="off" aria-label="${L.number}" placeholder="${L.number}"><select name="carrier" aria-label="${L.carrier}"><option value="">${L.auto}</option>${TYPES.map(([v, n]) => `<option value="${v}">${n}</option>`).join("")}</select><input name="name" autocomplete="off" aria-label="${L.name}" placeholder="${L.name}"><div class="act"><button type="button" class="bt" data-act="cancel">${L.cancel}</button><button class="bt p">${L.save}</button></div></form>`;
    else h += `<div class="act"><button class="bt" data-act="add">${icon("plus")}${L.add}</button>${done.length ? `<button class="bt" data-act="history" aria-expanded="${!!this._done}">${icon("history")}${L.delivered} (${done.length})</button>` : ""}<button class="ib" data-act="refresh" aria-label="${L.refresh}" title="${L.refresh}">${icon("refresh")}</button></div>`;
    if (this._done && done.length) h += done.map((p) => this._item(p)).join("");
    list.innerHTML = h;
  }

  /** Zeitstrahl eines Tages. */
  _beam(list, now) {
    const hour = (v) => { const d = new Date(v); return d.getHours() + d.getMinutes() / 60; };
    const timed = list.filter((p) => p.exact), t = now ? hour(now) : null;
    let from = 9, to = 18;
    if (timed.length) {
      from = Math.floor(Math.min(...timed.map((p) => hour(p.planned_from)), t ?? 24));
      to = Math.ceil(Math.max(...timed.map((p) => hour(p.planned_to)), t ?? 0));
    } else if (t != null) { from = Math.min(from, Math.floor(t)); to = Math.max(to, Math.ceil(t)); }
    while (to - from < 5) { if (to < 24) to += 1; else from -= 1; }
    const span = to - from, step = span > 8 ? 2 : 1, pos = (x) => (Math.max(0, Math.min(1, (x - from) / span)) * 100).toFixed(2);
    const hours = []; for (let x = from; x < to; x += step) hours.push(`<span style="flex:${Math.min(step, to - x)}">${x}</span>`);
    const lanes = [...list].sort((a, b) => (a.exact ? hour(a.planned_from) : 99) - (b.exact ? hour(b.planned_from) : 99)).map((p) => {
      const a = p.exact ? pos(hour(p.planned_from)) : 0, b = p.exact ? pos(hour(p.planned_to)) : 100, stops = this._stops(p);
      return `<button class="lane" data-act="toggle" data-id="${esc(p.id)}" aria-expanded="${this._sel === p.id}" style="--c:${color(p.color)}"><i style="left:${a}%;width:${(b - a).toFixed(2)}%"></i><span style="left:min(${a}%,max(0px,calc(100% - 238px)))">${this._logo(p, 44)}<span class="tx"><b>${esc(this._window(p))}${stops ? ` · <span class="hi">${esc(stops)}</span>` : ""}</b><small>${esc(p.title)}</small></span></span></button>`;
    }).join("");
    const sel = list.find((p) => p.id === this._sel);
    return `<div class="box"><div class="axis"><div class="hrs">${hours.join("")}</div>${t != null && t >= from && t <= to ? `<i class="now" style="left:${pos(t)}%"></i>` : ""}${lanes}</div>${sel ? `<div class="det" style="padding:0 2px 2px"><div class="row in">${this._logo(sel, 46)}<span class="tx"><b>${esc(sel.title)}</b><small>${esc(this._sub(sel))}</small></span></div>${this._details(sel)}</div>` : ""}</div>`;
  }
  _sub(p) {
    const s = this._L.status[p.status] || p.status;
    const who = p.status === "at_pickup_point" && p.pickup_point ? p.pickup_point : p.sender && p.sender !== p.title ? p.sender : p.carrier_name;
    return `${who} · ${p.overdue ? this._L.late : s}`;
  }
  _item(p) {
    const L = this._L, on = this._sel === p.id, stops = this._stops(p);
    const today = p.status === "at_pickup_point" && p.pickup_until && parseDay(p.pickup_until) <= plus(new Date(), 1);
    const second = p.status === "delivered" && p.delivered_at ? this._time(p.delivered_at) : p.exact ? this._window(p) : stops;
    return `<div class="item" style="--c:${color(p.color)}"><button class="row" data-act="toggle" data-id="${esc(p.id)}" aria-expanded="${on}">${this._logo(p, 46)}<span class="tx"><b>${esc(p.title)}</b><small>${esc(this._sub(p))}</small></span><span class="rt"><b class="${today ? "warn" : ""}">${esc(this._when(p))}</b>${second ? `<small>${esc(second)}</small>` : ""}</span></button>${on ? `<div class="det">${this._details(p)}</div>` : ""}</div>`;
  }
  _details(p) {
    const L = this._L, id = `data-id="${esc(p.id)}"`, url = link(p.url), end = p.status === "delivered";
    const names = { registered: "tag", in_transit: "truck", out_for_delivery: "van", at_pickup_point: "store", delivered: "check", returning: "back", problem: "alert" };
    const steps = [...(p.history || [])].reverse();
    const one = (cls, ic, a, b) => `<div class="step ${cls}"><span class="ib">${icon(ic)}</span><span class="tx"><b>${esc(a)}</b><small>${esc(b)}</small></span></div>`;
    let h = `<div class="bars" style="--c:${color(p.color)}">${[1, 2, 3, 4].map((n) => `<i class="${n <= p.step ? "on" : ""}"></i>`).join("")}</div><div>`;
    if (p.planned_from) h += one("exp", "home", L.expected, `${this._when(p)}${p.exact ? `, ${this._window(p)}` : ""}${p.stops != null ? ` · ${this._stops(p)}` : ""}`);
    h += steps.map((s, n) => one(n ? "" : "now_", names[s.status] || "truck", L.status[s.status] || L.status.unknown, `${this._day(new Date(s.at))}, ${this._time(s.at)}${s.text ? ` · ${s.text}` : ""}`)).join("") || (p.planned_from ? "" : `<small>${L.noHistory}</small>`);
    h += "</div>";
    const facts = [p.sender, p.shop_name && p.shop_name !== p.sender && L.via(p.shop_name), p.tracking_number].filter(Boolean);
    if (facts.length) h += `<small class="nr">${esc(facts.join(" · "))}</small>`;
    if (this._ask === `name${p.id}`) return `${h}<form data-form="name" ${id}><input name="name" value="${esc(p.title)}" autocomplete="off" aria-label="${L.newName}"><div class="act"><button type="button" class="bt" data-act="cancel">${L.cancel}</button><button class="bt p">${L.save}</button></div></form>`;
    if (this._ask === `del${p.id}`) return `${h}<b>${L.sure}</b><div class="act"><button class="bt" data-act="cancel">${L.cancel}</button><button class="bt p" data-act="remove" ${id}>${L.yes}</button></div>`;
    const round = (act, ic, label) => `<button class="ib" data-act="${act}" ${id} aria-label="${label}" title="${label}">${icon(ic)}</button>`;
    const where = p.tracking_number || p.carrier === "amazon" ? p.carrier_name : p.shop_name || p.carrier_name;
    return `${h}<div class="act">${url ? `<a class="bt p" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${icon("open")}${esc(L.open(where))}</a>` : ""}${round("askname", "pencil", L.rename)}${end ? "" : round("done", "check", L.done)}${round("askdel", "trash", L.remove)}</div>`;
  }

  /** Echte Karte von Home Assistant, solange ein Dienst den Fahrer zeigt. */
  async _map(box) {
    const drivers = this._open.map((p) => p.driver).filter((e) => e && this._hass.states[e]?.attributes.latitude != null);
    const key = drivers.join();
    box.hidden = !drivers.length;
    if (!drivers.length) { this._mapCard = null; this._mapKey = ""; box.replaceChildren(); return; }
    if (this._mapKey === key && this._mapCard && box.contains(this._mapCard)) return;
    this._mapKey = key;
    try {
      const helpers = await window.loadCardHelpers();
      if (this._mapKey !== key) return;
      const card = helpers.createCardElement({ type: "map", entities: [...drivers.map((entity) => ({ entity })), ...(this._hass.states["zone.home"] ? [{ entity: "zone.home" }] : [])], theme_mode: "auto", auto_fit: true, hours_to_show: 0 });
      card.hass = this._hass;
      this._mapCard = card;
      box.replaceChildren(card);
    } catch { box.hidden = true; }
  }

  // --- Bedienung ---
  _again() { this._typing = false; this._last = undefined; this._render(); }
  async _service(name, data) {
    try { await this._hass.callService("paketdienste", name, data); }
    catch (err) { this.dispatchEvent(new CustomEvent("hass-notification", { bubbles: true, composed: true, detail: { message: err?.message || String(err) } })); return false; }
    return true;
  }
  async _click(event) {
    const node = event.target.closest?.("[data-act]");
    if (!node) return;
    const { act, id } = node.dataset;
    switch (act) {
      case "open": return this._openPopup();
      case "close": return this.shadowRoot.querySelector("dialog").close();
      case "toggle": this._sel = this._sel === id ? null : id; this._ask = null; return this._again();
      case "history": this._done = !this._done; return this._again();
      case "add": this._adding = true; this._again(); this._typing = true; return this._root.querySelector("[data-form=add] input").focus();
      case "askname": this._ask = `name${id}`; this._again(); this._typing = true; return this._root.querySelector("[data-form=name] input").select();
      case "askdel": this._ask = `del${id}`; return this._again();
      case "cancel": this._ask = null; this._adding = false; return this._again();
      case "remove": this._ask = null; this._sel = null; await this._service("remove_parcel", { parcel: id }); return this._again();
      case "done": this._sel = null; await this._service("mark_delivered", { parcel: id }); return this._again();
      case "refresh": node.disabled = true; await this._service("refresh", {}); node.disabled = false;
    }
  }
  async _submit(event) {
    event.preventDefault();
    const form = event.target, data = Object.fromEntries([...new FormData(form)].filter(([k, v]) => v || k === "name" && form.dataset.form === "name"));
    const ok = form.dataset.form === "add" ? await this._service("add_parcel", data) : await this._service("rename_parcel", { parcel: form.dataset.id, name: data.name });
    if (!ok) return;
    this._adding = false; this._ask = null;
    this._again();
  }
  _openPopup() {
    const path = this._config.navigation_path;
    if (path) { history.pushState(null, "", path); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); return; }
    let dialog = this.shadowRoot.querySelector("dialog");
    if (!dialog) {
      dialog = document.createElement("dialog");
      dialog.innerHTML = `<div class="hd"><span class="ib a">${icon("box", 24)}</span><b class="tx">${this._L.parcels}</b><button class="ib" data-act="close" aria-label="${this._L.close}">${icon("close")}</button></div><div class="body"></div>`;
      dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
      dialog.addEventListener("close", () => { this._typing = this._adding = false; this._ask = null; });
      this.shadowRoot.append(dialog);
    }
    this._paint(dialog.querySelector(".body"), this._state());
    dialog.showModal();
  }
}

if (!customElements.get("paketdienste-card")) {
  customElements.define("paketdienste-card", PaketdiensteCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "paketdienste-card", name: "Paketdienste", description: "Lieferungen mit Zeitfenster, Stopps, Karte und Verlauf", preview: true, documentationURL: "https://github.com/IngoPodolak/Paketdienste" });
  console.info(`%c Paketdienste %c ${VERSION} `, "background:#35d0c0;color:#0d1213", "");
}
