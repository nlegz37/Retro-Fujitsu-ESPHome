// =============================================================================
// Page web simplifiee de la clim (servie par l'ESP via web_server: js_include).
// - Accueil : jour, heure, temperature, mode, ventilation, consigne, eco, etat prog
// - Programmation : semainier par demi-heure, plages a glisser comme dans un agenda
// - Expert : la page ESPHome d'origine (toutes les entites)
// Les reglages passent par l'API REST de l'ESP (meme adresse que la page).
// =============================================================================

const MODES = [
  { api: "Off", label: "Arrêt" },
  { api: "Auto", label: "Auto" },
  { api: "Heat", label: "Chaud" },
  { api: "Cool", label: "Froid" },
  { api: "Dry", label: "Déshu" },
  { api: "Fan Only", label: "Ventil" },
];
const FANS = [
  { api: "Auto", label: "Auto" },
  { api: "Low", label: "Faible" },
  { api: "Medium", label: "Moyen" },
  { api: "High", label: "Fort" },
];
// Modes possibles dans une plage (lettre stockee dans l'ESP)
const PMODES = [
  { code: "A", label: "Auto", color: "#10B981" },
  { code: "C", label: "Chaud", color: "#F97316" },
  { code: "F", label: "Froid", color: "#3B82F6" },
  { code: "D", label: "Déshu", color: "#A855F7" },
  { code: "V", label: "Ventil", color: "#94A3B8" },
];
const HORS = ["Off", "Auto", "Chaud", "Froid", "Deshu", "Ventil"];
const HORS_LABEL = { Off: "Arrêt", Auto: "Auto", Chaud: "Chaud", Froid: "Froid", Deshu: "Déshu", Ventil: "Ventil" };
const DAYS = [
  { key: "Lun", label: "Lun" }, { key: "Mar", label: "Mar" }, { key: "Mer", label: "Mer" },
  { key: "Jeu", label: "Jeu" }, { key: "Ven", label: "Ven" }, { key: "Sam", label: "Sam" },
  { key: "Dim", label: "Dim" },
];
const GROUPS = [
  { key: "sem", label: "Semaine", days: [0, 1, 2, 3, 4] },
  { key: "we", label: "Week-end", days: [5, 6] },
  { key: "all", label: "Tous", days: [0, 1, 2, 3, 4, 5, 6] },
];
const CELLS = 48;           // demi-heures par jour
const ROW_H = 22;           // hauteur d'une demi-heure a l'ecran (px)

// ----------------------------------------------------------------------------- API
const enc = encodeURIComponent;
async function apiGet(domain, name) {
  try {
    const r = await fetch(`/${domain}/${enc(name)}`);
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; }
}
async function apiPost(path) {
  try { await fetch(path, { method: "POST" }); } catch (e) { /* ignore */ }
}
const setSelect = (name, opt) => apiPost(`/select/${enc(name)}/set?option=${enc(opt)}`);
const setNumber = (name, v) => apiPost(`/number/${enc(name)}/set?value=${enc(v)}`);
const setText = (name, v) => apiPost(`/text/${enc(name)}/set?value=${enc(v)}`);
const toggleSwitch = (name) => apiPost(`/switch/${enc(name)}/toggle`);

// ----------------------------------------------------------------------------- style
const css = `
#clim-ui{position:fixed;inset:0;z-index:9999;overflow:auto;background:#111827;color:#F1F5F9;
  font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;-webkit-user-select:none;user-select:none}
#clim-ui *{box-sizing:border-box}
#clim-ui .wrap{max-width:520px;margin:0 auto;padding:16px}
#clim-ui header{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px}
#clim-ui .date{font-size:14px;color:#94A3B8}
#clim-ui .time{font-size:22px;font-weight:600}
#clim-ui .nav button{margin-left:6px}
#clim-ui button{background:#1F2937;color:#F1F5F9;border:1px solid #374151;border-radius:10px;
  padding:9px 12px;font-size:14px;cursor:pointer}
#clim-ui button.on{background:#10B981;border-color:#10B981;color:#04110c;font-weight:600}
#clim-ui button.stby{background:#7DD3FC;border-color:#7DD3FC;color:#082f49;font-weight:600}
#clim-ui button:disabled{opacity:.4;cursor:default}
#clim-ui .card{background:#070E1B;border:1px solid #162038;border-radius:16px;padding:14px;margin-bottom:12px}
#clim-ui .lbl{font-size:12px;color:#94A3B8;margin-bottom:8px;text-transform:uppercase;letter-spacing:.04em}
#clim-ui .big{font-size:48px;font-weight:700;text-align:center}
#clim-ui .row{display:flex;flex-wrap:wrap;gap:6px}
#clim-ui .row button{flex:1 1 30%}
#clim-ui .sp{display:flex;align-items:center;justify-content:center;gap:18px}
#clim-ui .sp button{width:56px;height:56px;border-radius:28px;font-size:28px;padding:0}
#clim-ui .sp .v{font-size:36px;font-weight:700;min-width:110px;text-align:center}
#clim-ui .gscroll{max-height:60vh;overflow-y:auto;border:1px solid #1F2937;border-radius:10px;margin-bottom:12px}
#clim-ui .grid{position:relative;touch-action:pan-y}
#clim-ui .cell{height:${ROW_H}px;border-top:1px solid #1F2937;display:flex;align-items:center;font-size:11px;color:#64748B;padding-left:6px}
#clim-ui .cell.h{border-top-color:#374151}
#clim-ui .blk{position:absolute;left:52px;right:6px;border-radius:8px;color:#fff;font-size:13px;font-weight:600;
  padding:3px 8px;overflow:hidden;box-shadow:0 0 0 1px rgba(0,0,0,.3)}
#clim-ui .blk.sel{box-shadow:0 0 0 2px #fff}
#clim-ui .hdl{position:absolute;left:0;right:0;height:12px;cursor:ns-resize}
#clim-ui .hdl.t{top:-4px}#clim-ui .hdl.b{bottom:-4px}
#clim-ui .hdl::after{content:"";position:absolute;left:50%;top:5px;width:28px;height:3px;margin-left:-14px;border-radius:2px;background:rgba(255,255,255,.7)}
#clim-ui .days button{flex:1 1 12%;padding:8px 4px}
#clim-ui .days button.cur{background:#F1F5F9;color:#111827}
#clim-ui .grp button{flex:1 1 30%}
#clim-ui .grp button.cur{background:#F1F5F9;color:#111827}
#clim-ui .hint{font-size:12px;color:#94A3B8;margin:6px 0 10px}
#clim-ui .sticky{position:sticky;bottom:0;background:#111827;padding:10px 0;display:flex;gap:8px}
#clim-ui .sticky button{flex:1}
#clim-ui .save{background:#10B981;border-color:#10B981;color:#04110c;font-weight:700}
#clim-ui .dirty{color:#FBBF24;font-size:12px;text-align:center;margin-top:4px}
#clim-back{position:fixed;right:12px;bottom:12px;z-index:9999;background:#10B981;color:#04110c;border:0;
  border-radius:20px;padding:10px 16px;font-weight:700;font-family:system-ui,sans-serif;display:none}
`;

// ----------------------------------------------------------------------------- etat
const S = {
  view: "home",
  mode: null, fan: null, sp: null, eco: null, room: null, prog: null, progEtat: "",
  // programmation (edition locale)
  week: Array.from({ length: 7 }, () => Array(CELLS).fill("--")),
  loaded: false, dirty: false,
  target: { kind: "day", idx: 0 },   // jour ou groupe en cours d'edition
  sel: null,                         // index de cellule de debut du bloc selectionne
  hors: "Off", horsSp: 18,
  newMode: "A", newSp: 20,
};

// ----------------------------------------------------------------------------- outils
const $ = (h) => { const t = document.createElement("template"); t.innerHTML = h.trim(); return t.content.firstChild; };
const pad = (n) => String(n).padStart(2, "0");
const cellTime = (c) => `${pad(Math.floor(c / 2))}:${c % 2 ? "30" : "00"}`;
const spCode = (t) => String.fromCharCode(97 + (t - 16));
const codeSp = (ch) => ch.charCodeAt(0) - 97 + 16;
const pmode = (code) => PMODES.find((m) => m.code === code) || PMODES[0];

function parseDay(str) {
  const a = [];
  for (let i = 0; i < CELLS; i++) {
    const v = (str || "").substr(i * 2, 2);
    a.push(v && v.length === 2 && v !== "--" && /^[ACFDV][a-o]$/.test(v) ? v : "--");
  }
  return a;
}
function blocks(day) {
  const out = [];
  let i = 0;
  while (i < CELLS) {
    if (day[i] === "--") { i++; continue; }
    let j = i;
    while (j + 1 < CELLS && day[j + 1] === day[i]) j++;
    out.push({ start: i, end: j + 1, code: day[i] });
    i = j + 1;
  }
  return out;
}
function editDays() {
  return S.target.kind === "day" ? [S.target.idx] : GROUPS[S.target.idx].days;
}
function curDay() { return S.week[editDays()[0]]; }
function setCells(from, to, val) {
  for (const d of editDays()) for (let c = from; c < to; c++) S.week[d][c] = val;
  S.dirty = true;
}

// ----------------------------------------------------------------------------- rendu
let root, back;
function render() {
  if (!root) return;
  root.innerHTML = "";
  const w = $(`<div class="wrap"></div>`);
  w.appendChild(header());
  if (S.view === "home") home(w); else prog(w);
  root.appendChild(w);
}
function header() {
  const now = new Date();
  const d = now.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
  const h = $(`<header><div><div class="date">${S.nom ? S.nom + " · " : ""}${d}</div><div class="time">${pad(now.getHours())}:${pad(now.getMinutes())}</div></div>
    <div class="nav"></div></header>`);
  const nav = h.querySelector(".nav");
  if (S.view === "home") {
    nav.appendChild(btn("Programmation", () => { S.view = "prog"; loadProg(); render(); }));
  } else {
    nav.appendChild(btn("Accueil", () => {
      if (S.dirty && !confirmLeave()) return;
      S.view = "home"; render();
    }));
  }
  nav.appendChild(btn("Expert", expert));
  return h;
}
function confirmLeave() {
  // pas de boite de dialogue navigateur : on demande un second appui
  if (S._leaveArmed) { S._leaveArmed = false; S.dirty = false; return true; }
  S._leaveArmed = true;
  setTimeout(() => { S._leaveArmed = false; }, 3000);
  const el = root.querySelector(".dirty");
  if (el) el.textContent = "Modifications non enregistrées : appuyer à nouveau pour quitter sans enregistrer";
  return false;
}
function btn(txt, fn, cls = "") {
  const b = $(`<button class="${cls}">${txt}</button>`);
  b.addEventListener("click", fn);
  return b;
}
function progButton() {
  const dispo = S.progEtat && S.progEtat !== "Indisponible";
  const b = btn(dispo ? (S.prog ? "PROG" : "STBY") : "PROG",
    () => { toggleSwitch("Programmation"); S.prog = !S.prog; render(); },
    dispo ? (S.prog ? "on" : "stby") : "");
  if (!dispo) b.disabled = true;
  return b;
}

function home(w) {
  const t = $(`<div class="card"><div class="lbl">Température pièce</div>
    <div class="big">${S.room == null || isNaN(S.room) ? "--" : S.room.toFixed(1) + " °C"}</div></div>`);
  w.appendChild(t);

  const c = $(`<div class="card"><div class="lbl">Consigne</div><div class="sp"></div></div>`);
  const sp = c.querySelector(".sp");
  sp.appendChild(btn("−", () => changeSp(-1)));
  sp.appendChild($(`<div class="v">${S.sp == null || isNaN(S.sp) ? "--" : S.sp + " °C"}</div>`));
  sp.appendChild(btn("+", () => changeSp(1)));
  w.appendChild(c);

  const m = $(`<div class="card"><div class="lbl">Mode</div><div class="row"></div></div>`);
  for (const md of MODES) {
    m.querySelector(".row").appendChild(btn(md.label, () => { setSelect("Mode", md.api); S.mode = md.api; render(); },
      S.mode === md.api ? "on" : ""));
  }
  w.appendChild(m);

  const f = $(`<div class="card"><div class="lbl">Ventilation</div><div class="row"></div></div>`);
  for (const fn of FANS) {
    f.querySelector(".row").appendChild(btn(fn.label, () => { setSelect("Fan Speed", fn.api); S.fan = fn.api; render(); },
      S.fan === fn.api ? "on" : ""));
  }
  w.appendChild(f);

  const o = $(`<div class="card"><div class="lbl">Options</div><div class="row"></div></div>`);
  o.querySelector(".row").appendChild(btn("Éco", () => { toggleSwitch("Economy Mode"); S.eco = !S.eco; render(); },
    S.eco ? "on" : ""));
  o.querySelector(".row").appendChild(progButton());
  w.appendChild(o);
}
function changeSp(d) {
  if (S.sp == null || isNaN(S.sp)) return;
  const v = Math.max(16, Math.min(30, S.sp + d));
  S.sp = v; setNumber("Set Temperature", v); render();
}

function prog(w) {
  if (!S.loaded) { w.appendChild($(`<div class="card">Chargement de la programmation…</div>`)); return; }

  // Etat de la prog
  const st = $(`<div class="card"><div class="lbl">Programmation</div><div class="row"></div>
    <div class="hint">PROG = active, STBY = en veille (réglages conservés). Grisé = aucune plage définie.</div></div>`);
  st.querySelector(".row").appendChild(progButton());
  w.appendChild(st);

  // Choix du jour edite
  const dc = $(`<div class="card"><div class="lbl">Jour</div><div class="row days"></div>
    <div class="row cp" style="margin-top:8px"></div></div>`);
  DAYS.forEach((d, i) => dc.querySelector(".days").appendChild(btn(d.label, () => {
    S.target = { kind: "day", idx: i }; S.sel = null; S.copyOpen = false; render();
  }, S.target.idx === i ? "cur" : "")));
  const src = S.target.idx;
  if (!S.copyOpen) {
    dc.querySelector(".cp").appendChild(btn(`Copier ${DAYS[src].label} vers…`, () => {
      S.copyOpen = true; S.copyTo = new Set(); render();
    }));
  } else {
    // Panneau de copie : choix des jours de destination
    const pan = $(`<div style="width:100%"><div class="hint">Copier le planning de ${DAYS[src].label} vers :</div>
      <div class="row cdays"></div><div class="row cgrp" style="margin-top:6px"></div>
      <div class="row cact" style="margin-top:10px"></div></div>`);
    DAYS.forEach((d, i) => {
      if (i === src) return;
      pan.querySelector(".cdays").appendChild(btn(d.label, () => {
        if (S.copyTo.has(i)) S.copyTo.delete(i); else S.copyTo.add(i);
        render();
      }, S.copyTo.has(i) ? "on" : ""));
    });
    GROUPS.forEach((g) => pan.querySelector(".cgrp").appendChild(btn(g.label, () => {
      const tous = g.days.filter((d) => d !== src).every((d) => S.copyTo.has(d));
      for (const d of g.days) if (d !== src) { if (tous) S.copyTo.delete(d); else S.copyTo.add(d); }
      render();
    })));
    pan.querySelector(".cact").appendChild(btn("Fermer", () => { S.copyOpen = false; render(); }));
    const ok = btn(`Copier (${S.copyTo.size})`, () => {
      const ref = S.week[src].slice();
      const noms = [];
      for (const d of S.copyTo) { S.week[d] = ref.slice(); noms.push(DAYS[d].label); }
      S.dirty = true; S.copyOpen = false;
      S.copyMsg = `Planning de ${DAYS[src].label} copié vers ${noms.join(", ")}.`;
      render();
    }, "save");
    if (S.copyTo.size === 0) ok.disabled = true;
    pan.querySelector(".cact").appendChild(ok);
    dc.querySelector(".cp").appendChild(pan);
  }
  if (S.copyMsg) { dc.appendChild($(`<div class="hint">${S.copyMsg}</div>`)); S.copyMsg = ""; }
  w.appendChild(dc);

  // Reglages pour une nouvelle plage / la plage selectionnee
  const day = curDay();
  const selBlk = S.sel == null ? null : blocks(day).find((b) => S.sel >= b.start && S.sel < b.end);
  const edit = $(`<div class="card"><div class="lbl">${selBlk ? "Plage " + cellTime(selBlk.start) + " – " + cellTime(selBlk.end) : "Nouvelle plage"}</div>
    <div class="row pm"></div><div class="sp" style="margin-top:10px"></div><div class="row act" style="margin-top:10px"></div></div>`);
  const curMode = selBlk ? selBlk.code[0] : S.newMode;
  const curSp = selBlk ? codeSp(selBlk.code[1]) : S.newSp;
  PMODES.forEach((pm) => edit.querySelector(".pm").appendChild(btn(pm.label, () => {
    if (selBlk) setCells(selBlk.start, selBlk.end, pm.code + selBlk.code[1]); else S.newMode = pm.code;
    render();
  }, curMode === pm.code ? "on" : "")));
  const spb = edit.querySelector(".sp");
  const chg = (d) => {
    const v = Math.max(16, Math.min(30, curSp + d));
    if (selBlk) setCells(selBlk.start, selBlk.end, selBlk.code[0] + spCode(v)); else S.newSp = v;
    render();
  };
  spb.appendChild(btn("−", () => chg(-1)));
  spb.appendChild($(`<div class="v">${curSp} °C</div>`));
  spb.appendChild(btn("+", () => chg(1)));
  if (selBlk) {
    edit.querySelector(".act").appendChild(btn("Supprimer la plage", () => { setCells(selBlk.start, selBlk.end, "--"); S.sel = null; render(); }));
    edit.querySelector(".act").appendChild(btn("Terminé", () => { S.sel = null; render(); }));
  } else {
    edit.appendChild($(`<div class="hint">Glisser le doigt sur l'agenda pour créer une plage (pas de 30 min). Toucher une plage pour la modifier, tirer ses poignées pour l'allonger ou la raccourcir.</div>`));
  }
  w.appendChild(edit);

  // Agenda (zone defilante, position memorisee)
  const sc = $(`<div class="gscroll"></div>`);
  sc.appendChild(agenda(day));
  sc.addEventListener("scroll", () => { S.scrollTop = sc.scrollTop; });
  w.appendChild(sc);
  requestAnimationFrame(() => { sc.scrollTop = S.scrollTop ?? 12 * ROW_H; });

  // Hors plage
  const hp = $(`<div class="card"><div class="lbl">En dehors des plages</div><div class="row hm"></div>
    <div class="sp hs" style="margin-top:10px"></div></div>`);
  HORS.forEach((h) => hp.querySelector(".hm").appendChild(btn(HORS_LABEL[h], () => { S.hors = h; S.dirty = true; render(); },
    S.hors === h ? "on" : "")));
  if (S.hors !== "Off" && S.hors !== "Ventil") {
    const hs = hp.querySelector(".hs");
    hs.appendChild(btn("−", () => { S.horsSp = Math.max(16, S.horsSp - 1); S.dirty = true; render(); }));
    hs.appendChild($(`<div class="v">${S.horsSp} °C</div>`));
    hs.appendChild(btn("+", () => { S.horsSp = Math.min(30, S.horsSp + 1); S.dirty = true; render(); }));
  }
  w.appendChild(hp);

  // Enregistrer / annuler
  const bar = $(`<div class="sticky"></div>`);
  bar.appendChild(btn("Annuler", () => { S.dirty = false; S.sel = null; loadProg(); }));
  bar.appendChild(btn("Enregistrer", saveProg, "save"));
  w.appendChild(bar);
  w.appendChild($(`<div class="dirty">${S.dirty ? "Modifications non enregistrées" : ""}</div>`));
}

function agenda(day) {
  const g = $(`<div class="grid"></div>`);
  for (let c = 0; c < CELLS; c++) {
    g.appendChild($(`<div class="cell ${c % 2 === 0 ? "h" : ""}">${c % 2 === 0 ? cellTime(c) : ""}</div>`));
  }
  drawBlocks(g, day);
  attachDrag(g);
  return g;
}
// (Re)dessine les plages dans l'agenda existant, sans recreer la grille
function drawBlocks(g, day) {
  g.querySelectorAll(".blk").forEach((e) => e.remove());
  for (const b of blocks(day)) {
    const pm = pmode(b.code[0]);
    const isSel = S.sel != null && S.sel >= b.start && S.sel < b.end;
    const el = $(`<div class="blk ${isSel ? "sel" : ""}" style="top:${b.start * ROW_H}px;height:${(b.end - b.start) * ROW_H}px;background:${pm.color}">
      ${pm.label} ${codeSp(b.code[1])} °C · ${cellTime(b.start)}–${cellTime(b.end)}
      <div class="hdl t"></div><div class="hdl b"></div></div>`);
    el.dataset.start = b.start;
    g.appendChild(el);
  }
}

// Glisser : creer une plage sur une zone vide, ou redimensionner par les poignees.
// Au doigt : appui maintenu 0,3 s sur une zone vide pour creer (sinon la page defile) ;
// les poignees et les plages reagissent tout de suite. A la souris : immediat.
function attachDrag(g) {
  let drag = null, pending = null;
  const cellAt = (ev) => {
    const r = g.getBoundingClientRect();
    return Math.max(0, Math.min(CELLS - 1, Math.floor((ev.clientY - r.top) / ROW_H)));
  };
  const begin = (ev, d) => {
    drag = d;
    try { g.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ }
  };
  const cancel = () => {
    if (pending) { clearTimeout(pending.timer); pending = null; }
    if (drag && drag.orig) for (const d of editDays()) S.week[d] = drag.orig.slice();
    drag = null;
  };
  // Bloque le defilement de la page pendant un glisser au doigt
  g.addEventListener("touchmove", (ev) => { if (drag) ev.preventDefault(); }, { passive: false });

  g.addEventListener("pointerdown", (ev) => {
    const day = curDay();
    const c = cellAt(ev);
    const hdl = ev.target.closest(".hdl");
    const blkEl = ev.target.closest(".blk");
    if (hdl && blkEl) {
      const b = blocks(day).find((x) => x.start === +blkEl.dataset.start);
      begin(ev, { kind: hdl.classList.contains("t") ? "top" : "bot", b, orig: day.slice() });
      ev.preventDefault();
    } else if (blkEl) {
      drag = { kind: "tap", start: +blkEl.dataset.start, y: ev.clientY };
    } else if (ev.pointerType === "mouse") {
      begin(ev, { kind: "new", from: c, to: c, orig: day.slice(), moved: false });
      ev.preventDefault();
    } else {
      // au doigt : on attend un appui maintenu
      pending = { y: ev.clientY, timer: setTimeout(() => {
        pending = null;
        begin(ev, { kind: "new", from: c, to: c, orig: curDay().slice(), moved: false });
        setCells(c, c + 1, S.newMode + spCode(S.newSp));
        paintOnly();
        if (navigator.vibrate) navigator.vibrate(20);
      }, 300) };
    }
  });
  g.addEventListener("pointermove", (ev) => {
    if (pending && Math.abs(ev.clientY - pending.y) > 8) { clearTimeout(pending.timer); pending = null; return; }
    if (!drag) return;
    if (drag.kind === "tap") { if (Math.abs(ev.clientY - drag.y) > 8) drag = null; return; }
    const c = cellAt(ev);
    drag.moved = true;
    // on repart de l'etat d'origine a chaque mouvement
    for (const d of editDays()) S.week[d] = drag.orig.slice();
    if (drag.kind === "new") {
      drag.to = c;
      const a = Math.min(drag.from, c), z = Math.max(drag.from, c) + 1;
      setCells(a, z, S.newMode + spCode(S.newSp));
    } else {
      const b = drag.b;
      let s0 = b.start, e0 = b.end;
      if (drag.kind === "top") s0 = Math.min(c, e0 - 1); else e0 = Math.max(c + 1, s0 + 1);
      setCells(b.start, b.end, "--");
      setCells(s0, e0, b.code);
      S.sel = s0;
    }
    paintOnly();
  });
  g.addEventListener("pointerup", () => {
    if (pending) { clearTimeout(pending.timer); pending = null; return; }
    if (!drag) return;
    if (drag.kind === "tap") S.sel = (S.sel != null && S.sel === drag.start) ? null : drag.start;
    else if (drag.kind === "new") {
      if (!drag.moved) setCells(drag.from, drag.from + 1, S.newMode + spCode(S.newSp));   // simple clic : 30 min
      S.sel = Math.min(drag.from, drag.to);
    }
    drag = null;
    render();
  });
  g.addEventListener("pointercancel", () => { cancel(); render(); });
}
// Pendant le glisser : on ne redessine que l'agenda (plus fluide)
function paintOnly() {
  const g = root.querySelector(".grid");
  if (g) drawBlocks(g, curDay());
}

// ----------------------------------------------------------------------------- chargement / enregistrement
async function loadProg() {
  S.loaded = false; render();
  const res = await Promise.all(DAYS.map((d) => apiGet("text", "Prog " + d.key)));
  res.forEach((r, i) => { S.week[i] = parseDay(r ? (r.state ?? r.value ?? "") : ""); });
  const hm = await apiGet("select", "Prog hors plage mode");
  const hs = await apiGet("number", "Prog hors plage consigne");
  if (hm && HORS.includes(hm.state ?? hm.value)) S.hors = hm.state ?? hm.value;
  if (hs && !isNaN(+hs.value)) S.horsSp = Math.round(+hs.value);
  S.loaded = true; S.dirty = false; render();
}
async function saveProg() {
  for (let i = 0; i < 7; i++) await setText("Prog " + DAYS[i].key, S.week[i].join(""));
  await setSelect("Prog hors plage mode", S.hors);
  await setNumber("Prog hors plage consigne", S.horsSp);
  S.dirty = false; S.sel = null;
  await refresh();
  render();
  const el = root.querySelector(".dirty");
  if (el) el.textContent = "Programmation enregistrée";
}

// ----------------------------------------------------------------------------- rafraichissement
async function refresh() {
  const [m, f, n, e, r, p, pe, nom] = await Promise.all([
    apiGet("select", "Mode"), apiGet("select", "Fan Speed"), apiGet("number", "Set Temperature"),
    apiGet("switch", "Economy Mode"), apiGet("sensor", "Room Temp"), apiGet("switch", "Programmation"),
    apiGet("text_sensor", "Prog etat"), apiGet("text", "Nom du module"),
  ]);
  if (m) S.mode = m.state ?? m.value;
  if (f) S.fan = f.state ?? f.value;
  if (n) S.sp = n.value != null ? Math.round(+n.value) : NaN;
  if (e) S.eco = e.value === true || e.state === "ON";
  if (r) S.room = r.value != null ? +r.value : NaN;
  if (p) S.prog = p.value === true || p.state === "ON";
  if (pe) S.progEtat = pe.state ?? pe.value ?? "";
  if (nom) { S.nom = nom.state ?? nom.value ?? ""; if (S.nom) document.title = S.nom; }
}

function expert() {
  if (S.dirty && !confirmLeave()) return;
  root.style.display = "none";
  back.style.display = "block";
}

async function tick() {
  if (root.style.display === "none") return;
  await refresh();
  // pendant l'edition de la programmation, on ne redessine que l'entete et l'etat
  if (S.view === "home") render();
  else {
    const h = root.querySelector("header");
    if (h) h.replaceWith(header());
  }
}

function start() {
  const st = document.createElement("style");
  st.textContent = css;
  document.head.appendChild(st);
  root = document.createElement("div");
  root.id = "clim-ui";
  document.body.appendChild(root);
  back = document.createElement("button");
  back.id = "clim-back";
  back.textContent = "Accueil";
  back.addEventListener("click", () => { root.style.display = "block"; back.style.display = "none"; S.view = "home"; render(); });
  document.body.appendChild(back);
  render();
  refresh().then(render);
  setInterval(tick, 3000);
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
else start();
