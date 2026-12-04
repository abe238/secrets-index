/* secrets-index leaderboard. Plain JS, no build step, no chart library: every chart is HTML rows or a small SVG,
   positioned in percent. Reads data/index.json and data/methodology.json; every number on screen comes from them. */
(function () {
  "use strict";
  var D = null;
  /* edition "latest" = the newest edition of each machine; otherwise one edition (machines without it are hidden). */
  var state = { machine: "m5", op: "get1", mode: "all", sort: "median_ms", dir: 1, scale: "auto", tool: "", edition: "latest" };
  /* A plain section link (#methodology) stays in the address bar until a filter changes. */
  var keepAnchor = false;
  var layers = { p90: true, p99: true, unranked: true };
  var MODE_SECTIONS = {
    software: ["soft", "soft-vs-keychain", "soft-vs-other", "bypass", "v05-software"],
    chip: ["chip", "chip-vs-cache", "anchor", "bypass", "v05-chip"],
    keychain: ["soft-vs-keychain", "v05-keychain"],
    other: ["soft-vs-other", "bypass", "v05-other"],
    floor: []
  };
  /* Neutral two-letter monograms (no logos: their licenses vary). Listed explicitly so no two tools share one. */
  var MONO = {
    age: "AG", bw: "BW", bypass: "BY", dotenvx: "DX", fastsecrets: "FS", fnox: "FN", "fnox-lite": "FL", gopass: "GP", keepassxc: "KP",
    openbao: "OB", pass: "PA", passage: "PG", psst: "PT", rage: "RA", rbw: "RB", "secrets-bash": "SB", secretspec: "SP",
    security: "SC", sops: "SO", varlock: "VL", vault: "VT", floor: "--",
    dopbase: "DB", envchain: "EC", envio: "EV", kdbx: "KD", keypaste: "KT", kyvault: "KV", mise: "MI", tene: "TN"
  };
  /* Each entrant's own home: the project the benchmark installs. secrets-bash has no public home; security ships with macOS. */
  var HOME = {
    age: "https://github.com/FiloSottile/age", rage: "https://github.com/str4d/rage", sops: "https://github.com/getsops/sops",
    gopass: "https://github.com/gopasspw/gopass", passage: "https://github.com/FiloSottile/passage",
    pass: "https://git.zx2c4.com/password-store/", fnox: "https://github.com/jdx/fnox", "fnox-lite": "https://github.com/jdx/fnox",
    dotenvx: "https://github.com/dotenvx/dotenvx", secretspec: "https://github.com/cachix/secretspec",
    openbao: "https://github.com/openbao/openbao", vault: "https://github.com/hashicorp/vault",
    varlock: "https://github.com/dmno-dev/varlock", psst: "https://www.npmjs.com/package/psst-cli",
    keepassxc: "https://github.com/keepassxreboot/keepassxc", rbw: "https://github.com/doy/rbw",
    bw: "https://github.com/bitwarden/clients", bypass: "https://github.com/yaroshevych/bypass",
    dopbase: "https://github.com/dophq/dopbase", envchain: "https://github.com/sorah/envchain",
    envio: "https://github.com/humblepenguinn/envio", kdbx: "https://github.com/daxartio/kdbx",
    keypaste: "https://github.com/notinferred/keypaste", kyvault: "https://github.com/webkubor/kyvault",
    mise: "https://github.com/jdx/mise", tene: "https://github.com/tene-ai/tene",
    fastsecrets: "https://fastsecrets.abediaz.ai"
  };
  var FS_GITHUB = "https://github.com/abe238/fastsecrets";

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { if (attrs[k] != null) e.setAttribute(k, attrs[k]); });
    if (text != null) e.textContent = text;
    return e;
  }
  function f2(x) { return x == null ? "-" : x.toFixed(2); }
  function fms(x) { return x == null ? "-" : (x >= 100 ? x.toFixed(0) : x >= 10 ? x.toFixed(1) : x.toFixed(2)); }
  function src(s) { return D.source_base + s.path + "#L" + s.line; }
  function srcLink(text, s, cls) { return el("a", { href: src(s), title: s.path + " line " + s.line, class: cls }, text); }
  function short(id) { return id.replace(/\.[^.]+$/, ""); } /* tool.config (drops the op) */
  function modeOf(id) { return D.modes.filter(function (m) { return m.id === id; })[0]; }
  /* Editions: D.machines has one entry per (machine, edition), newest edition first. */
  function edsOf(mid) { return D.machines.filter(function (m) { return m.id === mid; }).map(function (m) { return m.edition; }); }
  function edFor(mid) { var e = edsOf(mid); return state.edition !== "latest" && e.indexOf(state.edition) >= 0 ? state.edition : e[0]; }
  function edInfo(e) { return D.editions.filter(function (x) { return x.id === e; })[0]; }
  function edText(e) { return "edition " + e + ", data " + edInfo(e).date; }
  function machineOf(id) { var e = edFor(id); return D.machines.filter(function (m) { return m.id === id && m.edition === e; })[0]; }
  function machine() { return machineOf(state.machine); }
  /* The machines shown: every machine (newest edition each), or only those measured in the chosen edition. */
  function views() {
    var seen = {}, out = [];
    D.machines.forEach(function (m) {
      if (seen[m.id] || (state.edition !== "latest" && edsOf(m.id).indexOf(state.edition) < 0)) return;
      seen[m.id] = true; out.push(machineOf(m.id));
    });
    return out;
  }
  function rowsFor(mid) { var e = edFor(mid); return D.rows.filter(function (r) { return r.machine === mid && r.edition === e; }); }
  function noteTag(r) {
    var n = D.entrant_notes && D.entrant_notes[r.tool];
    return n ? el("span", { class: "tag tag-note", title: n.text }, n.label) : null;
  }
  function measured(r) { return r.median_ms != null; }
  function badge(tool, cls) { return el("span", { class: (cls || "mono-badge"), "aria-hidden": "true" }, MONO[tool] || tool.slice(0, 2).toUpperCase()); }
  function authorTag() { return el("span", { class: "tag", title: "Written by the benchmark's author" }, "author"); }

  /* A short human label for a row that is not ranked, from its published reasons. The full list stays one tap away. */
  function nrInfo(r) {
    var rs = r.not_ranked_because || [], all = rs.join("; "), m;
    if ((m = /failed validation \((\d+) of (\d+)/.exec(all))) return measured(r)
      ? { label: "Failed validation (" + m[1] + " of " + m[2] + ")", measured: true }  /* timed in some sessions */
      : { label: "Not measured: failed validation (" + m[1] + " of " + m[2] + ")", measured: false };
    if (!measured(r)) return { label: "Not measured", measured: false };
    if (/floor \(reference\)/.test(all)) return { label: "Reference floor, never ranked", measured: true };
    if (/timeouts already exceed/.test(all)) return { label: "Not ranked: timeouts over 1%", measured: true };
    if ((m = /(\d+) sessions \(< 5\)/.exec(all))) return { label: "Not ranked: fewer than 5 sessions", measured: true };
    if (/composition/.test(all)) return { label: "Not ranked: composition", measured: true };
    return { label: "Not ranked: " + (rs[0] || "see the published table"), measured: true };
  }
  function nrNode(r) {
    /* The short label is itself the tap target, with "why" inside it, so a closed row keeps the table's row height. */
    var info = nrInfo(r), wrap = el("span", { class: "nr" });
    var d = el("details"), s = el("summary", { title: r.not_ranked_because.join("; ") }), ul = el("ul");
    var lab = el("span", { class: "nr-label" }, info.label + " ");
    lab.appendChild(el("span", { class: "nr-cue" }, "why"));
    s.appendChild(lab);
    s.appendChild(el("span", { class: "sr" }, ": show all reasons for " + r.id));
    r.not_ranked_because.forEach(function (t) { ul.appendChild(el("li", null, t)); });
    d.appendChild(s); d.appendChild(ul); wrap.appendChild(d);
    return wrap;
  }

  /* ---------- scales ---------- */
  function niceCeil(v) { var p = Math.pow(10, Math.floor(Math.log10(v))), n = v / p; return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * p; }
  /* Maps a value to a percent of the track. The top 82% is used so the value label always fits to the right. */
  function mkScale(vals, log, span, decades) {
    span = span || 82;
    vals = vals.filter(function (v) { return v != null && v > 0; });
    if (!vals.length) vals = [1];
    var mx = Math.max.apply(null, vals), mn = Math.min.apply(null, vals), lo, hi, ticks = [];
    if (log) {
      lo = Math.pow(10, Math.floor(Math.log10(mn)));
      hi = niceCeil(mx);
      for (var p = lo; p <= hi * 1.0001; p *= 10) (decades ? [1] : [1, 2, 5]).forEach(function (k) { var t = p * k; if (t >= lo * 0.999 && t <= hi * 1.0001) ticks.push(t); });
      var f = function (v) { return span * (Math.log10(Math.max(v, lo)) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo)); };
      f.ticks = ticks; f.log = true; return f;
    }
    hi = niceCeil(mx); lo = 0;
    var step = hi / (decades ? 2 : 5); for (var t = 0; t <= hi + 1e-9; t += step) ticks.push(+t.toFixed(6));
    var g = function (v) { return span * v / hi; };
    g.ticks = ticks; g.log = false; return g;
  }
  function useLog(vals) {
    if (state.scale !== "auto") return state.scale === "log";
    vals = vals.filter(function (v) { return v != null && v > 0; });
    if (!vals.length) return false;
    return Math.max.apply(null, vals) / Math.min.apply(null, vals) > 25;
  }
  function tickLabel(t) { return t >= 1 ? String(+t.toFixed(2)) : String(+t.toPrecision(2)); }
  function axisNode(sc, unit) {
    var ax = el("div", { class: "axis", "aria-hidden": "true" });
    sc.ticks.forEach(function (t) { var s = el("span", null, tickLabel(t) + (unit || "")); s.style.left = sc(t) + "%"; ax.appendChild(s); });
    return ax;
  }
  function gridLines(track, sc) {
    sc.ticks.forEach(function (t) { var g = el("i", { class: "grid-line" }); g.style.left = sc(t) + "%"; track.appendChild(g); });
  }

  /* ---------- tooltip ---------- */
  var tip = null;
  function showTip(r, anchor, extra) {
    tip = tip || $("#tip");
    if (document.documentElement.classList.contains("export")) return;
    tip.innerHTML = "";
    var h = el("strong", null, r.id);
    if (r.author) { h.appendChild(document.createTextNode(" ")); h.appendChild(authorTag()); }
    tip.appendChild(h);
    var mm = machineOf(r.machine);
    var rowsT = [["machine", mm ? mm.label + ", edition " + r.edition : r.machine], ["key mode", (modeOf(r.mode) || {}).label || r.mode]];
    if (r.setting) rowsT.push(["setting", r.setting.length > 90 ? r.setting.slice(0, 88) + "..." : r.setting]);
    if (noteTag(r)) rowsT.push(["note", D.entrant_notes[r.tool].label]);
    if (measured(r)) {
      rowsT.push(["median", f2(r.median_ms) + " ms"], ["session medians", f2(r.min_session_median_ms) + " to " + f2(r.max_session_median_ms) + " ms"],
        ["p90", f2(r.p90_ms) + " ms"], ["p99", f2(r.p99_ms) + " ms"], ["failures", r.failures + " of " + r.attempts]);
    }
    rowsT.push(["rank", r.ranked ? "#" + r.rank : nrInfo(r).label]);
    (extra || []).forEach(function (x) { rowsT.push(x); });
    rowsT.forEach(function (p) { var d = el("div", { class: "tr" }); d.appendChild(el("span", null, p[0])); d.appendChild(el("b", null, p[1])); tip.appendChild(d); });
    tip.appendChild(el("div", { class: "tn" }, "Source: " + r.source.path + " line " + r.source.line + ". Click for every result of " + r.tool + "."));
    tip.hidden = false;
    var b = anchor.getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
    var x = b.left + window.scrollX + Math.min(b.width * 0.35, 260);
    x = Math.max(window.scrollX + 8, Math.min(x, window.scrollX + document.documentElement.clientWidth - tw - 8));
    var y = b.bottom + window.scrollY + 6;
    if (b.bottom + th + 12 > window.innerHeight) y = b.top + window.scrollY - th - 6;
    tip.style.left = x + "px"; tip.style.top = y + "px";
  }
  function hideTip() { if (tip) tip.hidden = true; }

  /* ---------- keyboard: one tab stop per chart, arrows move between rows ---------- */
  function roving(container, sel) {
    var items = $$(sel, container);
    items.forEach(function (it, i) { it.tabIndex = i === 0 ? 0 : -1; });
    container.onkeydown = function (e) {
      var items2 = $$(sel, container), i = items2.indexOf(document.activeElement);
      if (i < 0) return;
      var n = null;
      if (e.key === "ArrowDown" || e.key === "ArrowRight") n = Math.min(items2.length - 1, i + 1);
      else if (e.key === "ArrowUp" || e.key === "ArrowLeft") n = Math.max(0, i - 1);
      else if (e.key === "Home") n = 0;
      else if (e.key === "End") n = items2.length - 1;
      else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); items2[i].click(); return; }
      if (n == null) return;
      e.preventDefault();
      items2[i].tabIndex = -1; items2[n].tabIndex = 0; items2[n].focus();
    };
  }

  /* ---------- one chart row ---------- */
  function rowNode(r, sc, opts) {
    opts = opts || {};
    var li = el("li", { class: "crow m-" + r.mode + (r.ranked ? "" : " unranked"), "data-id": short(r.id), "data-row": r.id });
    var label = r.id + (r.author ? ", author's entrant" : "") + ". " + (measured(r) ? "Median " + f2(r.median_ms) + " ms, p90 " + f2(r.p90_ms) + ", p99 " + f2(r.p99_ms) + ". " : "") +
      (r.ranked ? "Rank " + r.rank + "." : nrInfo(r).label + ".") + " Press Enter for every result of " + r.tool + ".";
    li.setAttribute("aria-label", label);
    var lab = el("div", { class: "clab" });
    lab.appendChild(el("span", { class: "rk" }, r.ranked ? String(r.rank) : "-"));
    lab.appendChild(el("span", { class: "sw", "aria-hidden": "true" }));
    lab.appendChild(el("span", { class: "nm" }, opts.name || r.id));
    if (r.author) lab.appendChild(authorTag());
    li.appendChild(lab);
    var tr = el("div", { class: "track" });
    gridLines(tr, sc);
    if (measured(r)) {
      var xm = sc(r.median_ms), x90 = sc(r.p90_ms), x99 = sc(r.p99_ms);
      if (sc.log || opts.dots) {
        /* Log scale: a thin stem from the axis to a dot. Bar length on a log axis would not be proportional to time. */
        if (!opts.dots) { var st = el("i", { class: "stem" }); st.style.width = xm + "%"; tr.appendChild(st); }
        var d = el("i", { class: "dot" }); d.style.left = xm + "%"; tr.appendChild(d);
      }
      else { var b = el("i", { class: "bar" }); b.style.width = Math.max(0.4, xm) + "%"; tr.appendChild(b); }
      if (!opts.noWhisk) {
        var w = el("i", { class: "whisk" }); w.style.left = xm + "%"; w.style.width = Math.max(0, x99 - xm) + "%"; tr.appendChild(w);
        var t9 = el("i", { class: "tick90" }); t9.style.left = x90 + "%"; tr.appendChild(t9);
        var t99 = el("i", { class: "tick99" }); t99.style.left = x99 + "%"; tr.appendChild(t99);
      }
      var v = srcLink(f2(r.median_ms) + (r.ranked || opts.noWhisk ? "" : "  not ranked"), r.source, "val");
      v.tabIndex = -1;
      var vx = opts.noWhisk ? xm : Math.max(xm, x99);
      /* Far right: put the label before the dot so it never runs past the panel edge. */
      if (vx > 60) { v.classList.add("flip"); v.style.right = (100 - xm) + "%"; } else v.style.left = vx + "%";
      v.addEventListener("click", function (e) { e.stopPropagation(); });
      tr.appendChild(v);
    } else {
      var why = el("span", { class: "why" }, nrInfo(r).label); why.style.left = "0"; tr.appendChild(why);
    }
    li.appendChild(tr);
    li.addEventListener("mouseenter", function () { showTip(r, li); if (opts.onHover) opts.onHover(r, true); });
    li.addEventListener("mouseleave", function () { hideTip(); if (opts.onHover) opts.onHover(r, false); });
    li.addEventListener("focus", function () { showTip(r, li); if (opts.onHover) opts.onHover(r, true); });
    li.addEventListener("blur", function () { hideTip(); if (opts.onHover) opts.onHover(r, false); });
    li.addEventListener("click", function () { hideTip(); openDrawer(r.tool, r.machine, li); });
    return li;
  }

  function viewRows() {
    return rowsFor(state.machine).filter(function (r) { return r.op === state.op && (state.mode === "all" || r.mode === state.mode); });
  }
  function byMedian(a, b) {
    var x = a.median_ms == null ? Infinity : a.median_ms, y = b.median_ms == null ? Infinity : b.median_ms;
    return x - y || (a.id < b.id ? -1 : 1);
  }
  function subText(extra) {
    var m = machine(), mo = modeOf(state.mode);
    return [m.label, state.op, mo ? mo.label : "all key modes"].concat(extra || []).concat([edText(m.edition)]).join("  ·  ");
  }

  /* ---------- main chart ---------- */
  function renderBars() {
    var rows = viewRows().sort(byMedian), fig = $("#fig-bars"), box = $("#chart-bars");
    var vals = []; rows.forEach(function (r) { vals.push(r.median_ms, r.p99_ms); });
    var log = useLog(vals), sc = mkScale(vals, log);
    $$("input[name=scale]").forEach(function (i) { i.checked = (i.value === "log") === log; });
    $("[data-sub]", fig).textContent = subText([(log ? "log" : "linear") + " scale, ms"]);
    box.innerHTML = "";
    box.classList.toggle("no-p90", !layers.p90); box.classList.toggle("no-p99", !layers.p99); box.classList.toggle("no-unranked", !layers.unranked);
    if (!rows.length) { box.appendChild(el("p", { class: "chart-empty" }, "No rows for this machine, operation and key mode.")); return; }
    box.appendChild(axisNode(sc));
    var ul = el("ul", { class: "rows", "aria-label": "Rows by median, " + subText() });
    rows.forEach(function (r) { ul.appendChild(rowNode(r, sc)); });
    box.appendChild(ul);
    box.appendChild(el("p", { class: "axis-cap" }, "milliseconds, " + (log ? "log scale" : "linear scale from 0") + "  ·  " + (log ? "dot" : "bar") + ": median  ·  tall tick: p90  ·  line to short tick: p99  ·  hatched with rank \"-\": not ranked"));
    roving(ul, ".crow");
    renderLegend();
  }
  function renderLegend() {
    var lg = $("[data-legend]"); lg.innerHTML = "";
    var present = {}; rowsFor(state.machine).forEach(function (r) { if (r.op === state.op) present[r.mode] = true; });
    D.modes.filter(function (m) { return present[m.id]; }).forEach(function (m) {
      /* Clicking a legend entry sets the key-mode filter through its real radio, so the analytics change event fires. */
      var b = el("button", { type: "button", class: "m-" + m.id, "aria-pressed": state.mode === m.id ? "true" : "false", title: "Show only " + m.label + " rows (click again for all)" });
      b.appendChild(el("span", { class: "sw", "aria-hidden": "true" })); b.appendChild(document.createTextNode(m.label));
      b.addEventListener("click", function () { setMode(state.mode === m.id ? "all" : m.id); });
      lg.appendChild(b);
    });
  }
  function setMode(v) {
    var inp = $("#f-mode input[value='" + v + "']");
    if (!inp) return;
    inp.checked = true;
    inp.dispatchEvent(new Event("change", { bubbles: true }));
  }

  /* ---------- podium ---------- */
  function renderPodium() {
    var pod = $("#podium"); pod.innerHTML = "";
    var top = viewRows().filter(function (r) { return r.ranked; }).sort(function (a, b) { return a.rank - b.rank; }).slice(0, 3);
    if (!top.length) { pod.appendChild(el("li", { class: "podium-empty" }, "No ranked rows in this view.")); return; }
    top.forEach(function (r) {
      var li = el("li"), b = el("button", { type: "button", class: "m-" + r.mode, "aria-label": "Rank " + r.rank + ": " + r.id + ", median " + f2(r.median_ms) + " ms. Open every result of " + r.tool });
      b.appendChild(el("span", { class: "place" }, "#" + r.rank));
      b.appendChild(el("span", { class: "pid" }, r.id));
      var v = el("span", { class: "pval" }, f2(r.median_ms)); v.appendChild(el("small", null, "ms median")); b.appendChild(v);
      var meta = el("span", { class: "pmeta" });
      meta.appendChild(el("span", { class: "sw", "aria-hidden": "true" })); meta.appendChild(el("span", null, (modeOf(r.mode) || {}).label));
      meta.appendChild(el("span", null, "p99 " + f2(r.p99_ms)));
      if (r.author) meta.appendChild(authorTag());
      b.appendChild(meta);
      b.addEventListener("click", function () { openDrawer(r.tool, r.machine, b); });
      li.appendChild(b); pod.appendChild(li);
    });
  }

  /* ---------- tails (distribution) ---------- */
  function renderTails() {
    var fig = $("#fig-tails"), box = $("#chart-tails");
    var rows = viewRows().filter(measured).sort(function (a, b) { return a.p99_ms / a.median_ms - b.p99_ms / b.median_ms || byMedian(a, b); });
    $("[data-sub]", fig).textContent = subText(["multiple of each row's median, linear"]);
    box.innerHTML = "";
    if (!rows.length) { box.appendChild(el("p", { class: "chart-empty" }, "No measured rows in this view.")); return; }
    var mx = 1; rows.forEach(function (r) { mx = Math.max(mx, r.p99_ms / r.median_ms, r.max_session_median_ms / r.median_ms); });
    var mn = 1; rows.forEach(function (r) { mn = Math.min(mn, r.min_session_median_ms / r.median_ms); });
    var hi = Math.max(2, Math.ceil(mx * 2) / 2), lo = mn >= 0.8 ? 0.8 : 0.5, span = 84;
    var sc = function (v) { return span * (v - lo) / (hi - lo); };
    sc.ticks = [lo]; for (var t = 1; t <= hi + 1e-9; t += (hi > 4 ? 1 : 0.5)) sc.ticks.push(t);
    box.appendChild(axisNode(sc, "×"));
    var ul = el("ul", { class: "rows", "aria-label": "Rows by p99 as a multiple of the median, steadiest first" });
    rows.forEach(function (r) {
      var li = rowNode(r, sc, { dots: true, noWhisk: true });
      var tr = $(".track", li); tr.innerHTML = ""; gridLines(tr, sc);
      var a = r.min_session_median_ms / r.median_ms, b2 = r.max_session_median_ms / r.median_ms, p9 = r.p90_ms / r.median_ms, p99 = r.p99_ms / r.median_ms;
      var band = el("i", { class: "bar" }); band.style.left = sc(a) + "%"; band.style.width = Math.max(0.6, sc(b2) - sc(a)) + "%";
      band.style.background = "color-mix(in srgb, var(--c) 40%, transparent)"; band.style.borderRadius = "4px"; tr.appendChild(band);
      var w = el("i", { class: "whisk" }); w.style.left = sc(1) + "%"; w.style.width = (sc(p99) - sc(1)) + "%"; tr.appendChild(w);
      var d = el("i", { class: "dot" }); d.style.left = sc(1) + "%"; d.style.background = "var(--ink)"; d.style.width = d.style.height = "10px"; d.style.marginLeft = "-5px"; d.style.top = "7px"; tr.appendChild(d);
      var t9 = el("i", { class: "tick90" }); t9.style.left = sc(p9) + "%"; tr.appendChild(t9);
      var t99 = el("i", { class: "tick99" }); t99.style.left = sc(p99) + "%"; tr.appendChild(t99);
      var v = srcLink("p99 " + p99.toFixed(2) + "×", r.source, "val"); v.tabIndex = -1; v.style.left = sc(p99) + "%";
      v.addEventListener("click", function (e) { e.stopPropagation(); }); tr.appendChild(v);
      li.setAttribute("aria-label", r.id + ". Session medians " + a.toFixed(2) + " to " + b2.toFixed(2) + " times the median; p90 " + p9.toFixed(2) + " times; p99 " + p99.toFixed(2) + " times. Press Enter for every result of " + r.tool + ".");
      ul.appendChild(li);
    });
    box.appendChild(ul);
    box.appendChild(el("p", { class: "axis-cap" }, "times the row's median (1× = the median)  ·  steadiest first, by p99"));
    roving(ul, ".crow");
    box.appendChild(altTable(["Row", "Median ms", "Session medians ms", "p90 ms", "p99 ms", "p99 / median"], rows.map(function (r) {
      return [r.id, f2(r.median_ms), f2(r.min_session_median_ms) + " to " + f2(r.max_session_median_ms), f2(r.p90_ms), f2(r.p99_ms), (r.p99_ms / r.median_ms).toFixed(2)];
    })));
  }

  function altTable(head, rows) {
    var d = el("details", { class: "alt" }); d.appendChild(el("summary", null, "Show as a table"));
    var t = el("table"), th = el("thead"), tr = el("tr");
    head.forEach(function (h) { tr.appendChild(el("th", { scope: "col" }, h)); }); th.appendChild(tr); t.appendChild(th);
    var tb = el("tbody");
    rows.forEach(function (r) { var x = el("tr"); r.forEach(function (c) { var td = el("td"); if (c instanceof Node) td.appendChild(c); else td.textContent = c; x.appendChild(td); }); tb.appendChild(x); });
    t.appendChild(tb);
    var sc = el("div", { class: "table-scroll" }); sc.appendChild(t); d.appendChild(sc);
    return d;
  }

  /* ---------- key-mode small multiples ---------- */
  function renderModes() {
    var fig = $("#fig-modes"), box = $("#chart-modes");
    var all = rowsFor(state.machine).filter(function (r) { return r.op === state.op; });
    var vals = []; all.forEach(function (r) { vals.push(r.median_ms); });
    var log = useLog(vals), sc = mkScale(vals, log, 74, true);
    $("[data-sub]", fig).textContent = subText(["median, " + (log ? "log" : "linear") + " scale, ms, shared"]);
    box.innerHTML = "";
    var alt = [];
    D.modes.forEach(function (m) {
      var rs = all.filter(function (r) { return r.mode === m.id && measured(r); }).sort(byMedian);
      if (!rs.length) return;
      var p = el("div", { class: "mini m-" + m.id + (state.mode !== "all" && state.mode !== m.id ? " off" : "") });
      var h = el("h4"); h.appendChild(el("span", { class: "sw", "aria-hidden": "true" })); h.appendChild(document.createTextNode(m.label)); p.appendChild(h);
      var ranked = rs.filter(function (r) { return r.ranked; }).length;
      p.appendChild(el("p", { class: "mini-sub" }, rs.length + " rows, " + ranked + " ranked"));
      p.appendChild(axisNode(sc));
      var ul = el("ul", { class: "rows", "aria-label": m.label + " rows by median" });
      rs.forEach(function (r) { ul.appendChild(rowNode(r, sc, { name: short(r.id), noWhisk: true })); alt.push([m.label, r.id, f2(r.median_ms), r.ranked ? String(r.rank) : nrInfo(r).label]); });
      p.appendChild(ul); roving(ul, ".crow");
      box.appendChild(p);
    });
    if (!alt.length) box.appendChild(el("p", { class: "chart-empty" }, "No rows for this operation."));
    else box.appendChild(altTable(["Key mode", "Row", "Median ms", "Rank"], alt));
  }

  /* ---------- machines ---------- */
  function syncHover(r, on) {
    $$("#chart-machines .crow").forEach(function (li) { li.classList.toggle("hl", on && li.getAttribute("data-id") === short(r.id)); });
  }
  function renderMachines() {
    var fig = $("#fig-machines"), box = $("#chart-machines");
    var vs = views(), eds = {}; vs.forEach(function (m) { eds[m.edition] = true; });
    var edl = Object.keys(eds).length === 1 ? edText(vs[0].edition) : "newest edition of each machine (named on each panel)";
    $("[data-sub]", fig).textContent = [state.op, (modeOf(state.mode) || { label: "all key modes" }).label, "median, ms, one scale per machine", edl].join("  ·  ");
    box.innerHTML = "";
    var alt = [];
    vs.forEach(function (m) {
      var rs = rowsFor(m.id).filter(function (r) { return r.op === state.op && measured(r) && (state.mode === "all" || r.mode === state.mode); }).sort(byMedian);
      if (!rs.length) return;
      var vals = rs.map(function (r) { return r.median_ms; });
      var log = useLog(vals), sc = mkScale(vals, log, 74, true);
      var p = el("div", { class: "mini" + (m.id === state.machine ? " cur" : ""), "data-machine": m.id, "data-edition": m.edition });
      p.appendChild(el("h4", null, m.label + "  ·  " + m.edition + (m.id === state.machine ? "  (selected)" : "")));
      p.appendChild(el("p", { class: "mini-sub" }, rs.filter(function (r) { return r.ranked; }).length + " ranked of " + rs.length + "  ·  " + (log ? "log" : "linear") + " scale"));
      p.appendChild(axisNode(sc));
      var ul = el("ul", { class: "rows", "aria-label": m.label + ", " + state.op + " rows by median" });
      rs.forEach(function (r) { ul.appendChild(rowNode(r, sc, { name: short(r.id), noWhisk: true, onHover: syncHover })); alt.push([m.label + ", " + m.edition, r.id, f2(r.median_ms), r.ranked ? String(r.rank) : nrInfo(r).label]); });
      p.appendChild(ul); roving(ul, ".crow");
      box.appendChild(p);
    });
    if (alt.length) box.appendChild(altTable(["Machine", "Row", "Median ms", "Rank on that machine"], alt));
  }

  /* ---------- par20 vs get1 ---------- */
  function renderPar() {
    var fig = $("#fig-par"), box = $("#chart-par");
    var m = machine(), mo = modeOf(state.mode);
    $("[data-sub]", fig).textContent = [m.label, mo ? mo.label : "all key modes", "par20 vs get1, log-log, ms", "not tied to the operation filter", edText(m.edition)].join("  ·  ");
    box.innerHTML = "";
    var rows = rowsFor(state.machine).filter(function (r) { return state.mode === "all" || r.mode === state.mode; });
    var g = {}, pts = [];
    rows.forEach(function (r) { if (r.op === "get1" && measured(r)) g[short(r.id)] = r; });
    rows.forEach(function (r) { if (r.op === "par20" && measured(r) && g[short(r.id)]) pts.push({ a: g[short(r.id)], b: r }); });
    if (!pts.length) { box.appendChild(el("p", { class: "chart-empty" }, "No row in this view was measured both ways on this machine.")); return; }
    var vals = []; pts.forEach(function (p) { vals.push(p.a.median_ms, p.b.median_ms, p.a.median_ms * 20); });
    var lo = Math.pow(10, Math.floor(Math.log10(Math.min.apply(null, vals)))), hi = niceCeil(Math.max.apply(null, vals));
    var L = function (v) { return 100 * (Math.log10(v) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo)); };
    var wrap = el("div", { class: "scatter-wrap" }), sc = el("div", { class: "scatter" });
    var plot = el("div", { class: "plot" });
    var ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 100 100"); svg.setAttribute("preserveAspectRatio", "none"); svg.setAttribute("aria-hidden", "true"); svg.style.overflow = "hidden";
    var ticks = []; for (var p = lo; p <= hi * 1.0001; p *= 10) [1, 2, 5].forEach(function (k) { if (p * k <= hi * 1.0001) ticks.push(p * k); });
    ticks.forEach(function (t) {
      var x = L(t);
      var gl = document.createElementNS(ns, "line"); gl.setAttribute("class", "gl"); gl.setAttribute("x1", x); gl.setAttribute("x2", x); gl.setAttribute("y1", 0); gl.setAttribute("y2", 100); svg.appendChild(gl);
      var gl2 = document.createElementNS(ns, "line"); gl2.setAttribute("class", "gl"); gl2.setAttribute("y1", 100 - x); gl2.setAttribute("y2", 100 - x); gl2.setAttribute("x1", 0); gl2.setAttribute("x2", 100); svg.appendChild(gl2);
      var xt = el("span", { class: "xt" }, tickLabel(t)); xt.style.left = x + "%"; sc.appendChild(xt);
      var yt = el("span", { class: "yt" }, tickLabel(t)); yt.style.top = (100 - x) + "%"; sc.appendChild(yt);
    });
    [[1, "as fast as one read"], [20, "as slow as 20 reads in a row"]].forEach(function (k) {
      var ln = document.createElementNS(ns, "line"); ln.setAttribute("class", "ref");
      var x1 = 0, y1 = L(lo * k[0]), x2 = 100, y2 = L(hi * k[0]);
      ln.setAttribute("x1", x1); ln.setAttribute("y1", 100 - y1); ln.setAttribute("x2", x2); ln.setAttribute("y2", 100 - y2); svg.appendChild(ln);
      /* Label each line where it is inside the box. */
      var xv = k[0] === 1 ? hi / 2.2 : (hi / 20) / 2.2, lx = L(xv), ly = L(xv * k[0]);
      if (ly <= 100 && lx >= 0) { var rl = el("span", { class: "reflab" }, k[1]); rl.style.left = lx + "%"; rl.style.top = "calc(" + (100 - ly) + "% - 18px)"; rl.style.transform = "translateX(-60%)"; sc.appendChild(rl); }
    });
    plot.appendChild(svg); sc.insertBefore(plot, sc.firstChild);
    pts.sort(function (p1, p2) { return p1.b.median_ms - p2.b.median_ms; });
    var placed = [];
    var group = el("div", { role: "list", "aria-label": "Rows measured both ways" });
    pts.forEach(function (pt) {
      var x = L(pt.a.median_ms), y = 100 - L(pt.b.median_ms), r = pt.b;
      var b = el("button", { type: "button", role: "listitem", class: "pt m-" + r.mode + (pt.a.ranked && r.ranked ? "" : " unranked"), "data-row": r.id,
        "aria-label": short(r.id) + (r.author ? ", author's entrant" : "") + ": get1 median " + f2(pt.a.median_ms) + " ms, par20 median " + f2(r.median_ms) + " ms, " + (r.median_ms / pt.a.median_ms).toFixed(1) + " times one read. Press Enter for every result of " + r.tool + "." });
      b.style.left = x + "%"; b.style.top = y + "%";
      b.addEventListener("mouseenter", function () { showTip(r, b, [["get1 median", f2(pt.a.median_ms) + " ms"], ["par20 / get1", (r.median_ms / pt.a.median_ms).toFixed(1) + "×"]]); });
      b.addEventListener("focus", function () { showTip(r, b, [["get1 median", f2(pt.a.median_ms) + " ms"], ["par20 / get1", (r.median_ms / pt.a.median_ms).toFixed(1) + "×"]]); });
      b.addEventListener("mouseleave", hideTip); b.addEventListener("blur", hideTip);
      b.addEventListener("click", function () { hideTip(); openDrawer(r.tool, r.machine, b); });
      group.appendChild(b);
      /* Label a point only when no labeled point sits close by; the rest are named on hover and in the table. */
      var near = placed.filter(function (q) { return Math.abs(q.x - x) < 3 && Math.abs(q.y - y) < 3; })[0];
      if (near) { near.n += 1; near.lb.textContent = near.text + " +" + near.n + " more"; return; }
      var clash = placed.some(function (q) { return Math.abs(q.x - x) < 16 && Math.abs(q.y - y) < 3.5; });
      if (clash) return;
      var text = short(r.id) + (r.author ? " (author)" : "");
      var lb = el("span", { class: "plab" }, text); lb.style.left = x + "%"; lb.style.top = y + "%";
      if (x > 55) { lb.style.transform = "translate(calc(-100% - 9px), -50%)"; }
      sc.appendChild(lb); placed.push({ x: x, y: y, n: 0, lb: lb, text: text });
    });
    sc.appendChild(group);
    sc.appendChild(el("span", { class: "xcap" }, "get1 median, ms (log)"));
    sc.appendChild(el("span", { class: "ycap" }, "par20 median, ms (log)"));
    wrap.appendChild(sc); box.appendChild(wrap);
    /* After layout: flip any label that would run past the plot's right edge. */
    var R = sc.getBoundingClientRect();
    $$(".plab", sc).forEach(function (lb) { if (lb.getBoundingClientRect().right > R.right + 4) lb.style.transform = "translate(calc(-100% - 9px), -50%)"; });
    /* Narrow screens: a label that still runs past either edge, or two labels that touch, are dropped (each point
       keeps its name on hover, focus and in the table). Reference-line labels give way first. */
    var kept = [];
    $$(".plab, .reflab", sc).sort(function (a, b) { return (a.classList.contains("plab") ? 0 : 1) - (b.classList.contains("plab") ? 0 : 1); }).forEach(function (lb) {
      var b = lb.getBoundingClientRect();
      var out = b.left < R.left - 2 || b.right > R.right + 4;
      var hit = kept.some(function (k) { return b.left < k.right + 4 && b.right > k.left - 4 && b.top < k.bottom && b.bottom > k.top; });
      if (out || hit) lb.style.display = "none"; else kept.push(b);
    });
    roving(group, ".pt");
    box.appendChild(altTable(["Row", "get1 median ms", "par20 median ms", "par20 / get1"], pts.map(function (p) {
      return [short(p.b.id), srcLink(f2(p.a.median_ms), p.a.source), srcLink(f2(p.b.median_ms), p.b.source), (p.b.median_ms / p.a.median_ms).toFixed(1)];
    })));
  }

  /* ---------- controls, notes, table ---------- */
  function fillControls() {
    if (state.edition !== "latest" && !edInfo(state.edition)) state.edition = "latest";
    var es = $("#f-edition"); es.innerHTML = "";
    es.appendChild(el("option", { value: "latest" }, "Newest of each machine"));
    D.editions.forEach(function (e) {
      var names = {}; e.machines.forEach(function (id) { names[D.machines.filter(function (m) { return m.id === id; })[0].label.split(" (")[0]] = true; });
      names = Object.keys(names);
      es.appendChild(el("option", { value: e.id }, e.id + " (" + e.date + ", " + (names.length === 1 ? names[0] : names.length + " machines") + ")"));
    });
    es.value = state.edition;
    var vs = views();
    if (!vs.some(function (m) { return m.id === state.machine; })) state.machine = vs[0].id;
    var ms = $("#f-machine"); ms.innerHTML = "";
    vs.forEach(function (m) { ms.appendChild(el("option", { value: m.id }, m.label + "  ·  " + m.edition)); });
    ms.value = state.machine;
    var present = {}; rowsFor(state.machine).forEach(function (r) { present[r.op] = true; });
    var ops = D.ops.filter(function (o) { return present[o.id]; });
    if (!present[state.op]) state.op = ops[0].id;
    var os = $("#f-op"); os.innerHTML = "";
    ops.forEach(function (o) { os.appendChild(el("option", { value: o.id }, o.id)); });
    os.value = state.op;
    var modes = {}; rowsFor(state.machine).forEach(function (r) { modes[r.mode] = true; });
    if (state.mode !== "all" && !modes[state.mode]) state.mode = "all";
    var seg = $("#f-mode"); seg.innerHTML = "";
    [{ id: "all", label: "All" }].concat(D.modes.filter(function (m) { return modes[m.id]; })).forEach(function (m) {
      var lab = el("label", { class: "m-" + m.id });
      var inp = el("input", { type: "radio", name: "mode", value: m.id });
      if (m.id === state.mode) inp.checked = true;
      lab.appendChild(inp);
      if (m.id !== "all") lab.appendChild(el("span", { class: "sw", "aria-hidden": "true" }));
      lab.appendChild(document.createTextNode(m.label));
      seg.appendChild(lab);
    });
  }

  function notes() {
    var m = machine();
    var t = "Edition " + m.edition + " (data " + edInfo(m.edition).date + "). " + m.heading + ". Sessions used: " + m.sessions_used + " of " + m.sessions_recorded + ".";
    if (m.run_note) t += " " + m.run_note;
    if (edsOf(m.id).length > 1) t += " Other editions of this machine: " + edsOf(m.id).filter(function (e) { return e !== m.edition; }).join(", ") + " (edition switcher above).";
    if (m.id === "vps") t += " The strict view is the next machine option; the protocol requires both.";
    if (m.id === "vps-strict") t += " Main-session rows here are unranked; par20 and cold come from their own sessions.";
    if (!m.has_chip) t += " No chip rows: there is no Secure Enclave on Linux.";
    $("#machine-note").textContent = t;
    var op = D.ops.filter(function (o) { return o.id === state.op; })[0];
    $("#op-note").textContent = state.op + ": " + (op ? op.description : "");
    var mode = modeOf(state.mode);
    $("#mode-note").textContent = mode ? mode.label + ": " + mode.description : "All key modes in one table, ranked together by median. Compare like with like: the key mode is in each row.";
  }

  function sorter(a, b) {
    var k = state.sort, x = a[k], y = b[k];
    if (k === "rank") { x = x == null ? Infinity : x; y = y == null ? Infinity : y; }
    if (k === "ranked") { x = x ? 0 : 1; y = y ? 0 : 1; }
    var xn = x == null, yn = y == null;
    if (xn || yn) { if (xn && yn) return a.id < b.id ? -1 : 1; return xn ? 1 : -1; } /* missing values last */
    if (x < y) return -state.dir;
    if (x > y) return state.dir;
    return (a.median_ms == null ? Infinity : a.median_ms) - (b.median_ms == null ? Infinity : b.median_ms) || (a.id < b.id ? -1 : 1);
  }

  function idCell(r) {
    var td = el("td", { class: "id" });
    var b = el("button", { type: "button", title: "Every result of " + r.tool });
    b.appendChild(el("span", { class: "sw m-" + r.mode, "aria-hidden": "true" }));
    /* A line-break chance after each dot, so a narrow pinned column wraps at tool.config.op, never mid-word. */
    var rid = el("span", { class: "rid" });
    r.id.split(".").forEach(function (part, i, a) { rid.appendChild(document.createTextNode(part + (i < a.length - 1 ? "." : ""))); if (i < a.length - 1) rid.appendChild(el("wbr")); });
    b.appendChild(rid);
    b.addEventListener("click", function () { openDrawer(r.tool, r.machine, b); });
    td.appendChild(b);
    if (r.author) { td.appendChild(document.createTextNode(" ")); td.appendChild(authorTag()); }
    var nt = noteTag(r); if (nt) { td.appendChild(document.createTextNode(" ")); td.appendChild(nt); }
    return td;
  }

  function renderBoard() {
    var rows = viewRows().sort(sorter);
    var main = rows.filter(measured), nm = rows.filter(function (r) { return !measured(r); });
    var tb = $("#board-main"), nh = $("#board-nm-head"), nb = $("#board-nm");
    tb.innerHTML = ""; nh.innerHTML = ""; nb.innerHTML = "";
    if (!rows.length) {
      var tr0 = el("tr"); tr0.appendChild(el("td", { colspan: "10", class: "empty" }, "No rows for this machine, operation and key mode.")); tb.appendChild(tr0);
    }
    main.forEach(function (r) {
      var tr = el("tr", r.ranked ? null : { class: "unranked" });
      tr.appendChild(el("td", { class: "num rk" }, r.rank == null ? "" : String(r.rank)));
      tr.appendChild(idCell(r));
      tr.appendChild(el("td", null, r.key_at_rest));
      tr.appendChild(el("td", null, r.resident));
      [f2(r.median_ms), f2(r.min_session_median_ms) + ".." + f2(r.max_session_median_ms), f2(r.p90_ms), f2(r.p99_ms), r.failures + "/" + r.attempts].forEach(function (v) {
        var td = el("td", { class: "num" }); td.appendChild(srcLink(v, r.source)); tr.appendChild(td);
      });
      var st = el("td", { class: "status" });
      if (r.ranked) st.appendChild(el("span", { class: "yes" }, "ranked")); else st.appendChild(nrNode(r));
      tr.appendChild(st);
      tb.appendChild(tr);
    });
    if (nm.length) {
      var hr = el("tr", { class: "nmhead" }), hd = el("td", { colspan: "10" });
      var tg = el("button", { type: "button", "aria-expanded": nb.hidden ? "false" : "true", "aria-controls": "board-nm" }, "Not measured (" + nm.length + "): no timed sessions, so no numbers");
      tg.addEventListener("click", function () { nb.hidden = !nb.hidden; tg.setAttribute("aria-expanded", nb.hidden ? "false" : "true"); });
      hd.appendChild(tg); hr.appendChild(hd); nh.appendChild(hr);
      nm.forEach(function (r) {
        var tr = el("tr", { class: "unranked" });
        tr.appendChild(el("td", { class: "num rk" }, ""));
        tr.appendChild(idCell(r));
        tr.appendChild(el("td", null, r.key_at_rest));
        tr.appendChild(el("td", null, r.resident));
        var td = el("td", { colspan: "5", class: "nm-dash" }); td.appendChild(document.createTextNode("No timed sessions. "));
        td.appendChild(srcLink("Published line", r.source)); tr.appendChild(td);
        var st = el("td", { class: "status" }); st.appendChild(nrNode(r)); tr.appendChild(st);
        nb.appendChild(tr);
      });
    }
    $$("#board th button").forEach(function (b) {
      var k = b.getAttribute("data-sort");
      // aria-sort belongs on the column header, not the button inside it.
      b.closest("th").setAttribute("aria-sort", k === state.sort ? (state.dir === 1 ? "ascending" : "descending") : "none");
    });
  }

  /* Paired comparisons, told as "who is faster, by how much". The published fields stay as they are (a, b, diff_ms
     = a minus b, ci95_ms, result); this only puts the author's row first and names the winner in words. The verdict
     itself is never recomputed here: "A faster" or "B faster" comes from the published result. */
  function cmpView(c) {
    var authorIsA = c.a.split(".")[0] === D.author_entrant || c.b.split(".")[0] !== D.author_entrant;
    var me = authorIsA ? { id: c.a, med: c.a_median_ms } : { id: c.b, med: c.b_median_ms };
    var them = authorIsA ? { id: c.b, med: c.b_median_ms } : { id: c.a, med: c.a_median_ms };
    var same = me.id.split(".")[0] === them.id.split(".")[0];
    function nm(id) { return same ? short(id) : id.split(".")[0]; }
    /* Difference as "them minus me": positive means the author's row was faster. Same numbers, sign flipped when A is the author. */
    var sg = authorIsA ? -1 : 1, d = c.diff_ms == null ? null : sg * c.diff_ms;
    var ci = c.ci95_ms ? [sg * c.ci95_ms[0], sg * c.ci95_ms[1]].sort(function (x, y) { return x - y; }) : null;
    var v = { me: me, them: them, kind: "none", who: "", gap: null, ci: null, ratio: null };
    var res = c.result;
    if (res === "A faster" || res === "B faster") {
      var winA = res === "A faster", winMe = winA === authorIsA;
      v.kind = winMe ? "win" : "loss";
      v.who = nm(winMe ? me.id : them.id) + " faster";
      v.gap = Math.abs(d);
      v.ci = winMe ? ci : [-ci[1], -ci[0]];
      var fast = winMe ? me.med : them.med, slow = winMe ? them.med : me.med;
      if (fast > 0 && slow != null) v.ratio = slow / fast;
    } else if (res === "tie" || res === "tied") {  /* "tied" is stats.py's word (editions v0.4 and later) */
      v.kind = "tie"; v.who = "Too close to call";
      v.gap = d == null ? null : Math.abs(d);
    } else if (res === "no paired comparison") {
      v.kind = "none"; v.who = "No verdict";
      v.why = "The two rows ran in different passes, so they cannot be paired.";
    } else if (/^unresolved/.test(res)) {
      v.kind = "none"; v.who = "No verdict yet";
      v.why = "Fewer than 5 sessions on this machine, so the rule cannot be applied.";
    } else if (res === "inconclusive") {
      v.kind = "none"; v.who = "No verdict";
      v.why = "The 95% interval is too wide to call either row faster or the two a tie.";
    } else { v.kind = "none"; v.who = res; }
    return v;
  }
  function fx(r) { return r >= 10 ? r.toFixed(0) : r >= 2 ? r.toFixed(1) : r.toFixed(2); }
  function cmpWords(v) {
    if (v.kind === "win" || v.kind === "loss") return "by " + f2(v.gap) + " ms" + (v.ratio ? ", " + fx(v.ratio) + "× as fast" : "");
    if (v.kind === "tie") return "Gap " + f2(v.gap) + " ms is under the rule's threshold";
    var lo = v.me.med != null && v.them.med != null ? (v.me.med < v.them.med ? v.me : v.them) : null;
    return (v.why || "") + (lo ? " Medians alone: " + lo.id.split(".")[0] + " lower (" + f2(Math.min(v.me.med, v.them.med)) + " vs " + f2(Math.max(v.me.med, v.them.med)) + " ms)." : "");
  }
  function renderCmp() {
    var secs = state.mode === "all" ? null : MODE_SECTIONS[state.mode];
    var label = {}; D.sections.forEach(function (s) { label[s.id] = s.label; });
    var ed = edFor(state.machine);
    var cs = D.comparisons.filter(function (c) { return c.machine === state.machine && c.edition === ed && c.op === state.op && (!secs || secs.indexOf(c.section) >= 0); });
    $("#cmp-note").textContent = (ed === "v0.3.1" ? "" : ed === "v0.4" ? "Edition " + ed + " publishes only its Bypass vs fastsecrets comparisons (expected-v0.4/SUMMARY.md); the full claim set is under edition v0.3.1. " :
      "Edition " + ed + " compares every other entrant's row with every fastsecrets row of the same operation and store shape (expected-" + ed + "/SUMMARY.md); the section names the other entrant's key storage. ") + CMP_RULE;
    var views = cs.map(cmpView);
    /* One line that answers the question before the table does. */
    var tally = $("#cmp-tally"); tally.innerHTML = "";
    if (cs.length) {
      var n = { win: 0, loss: 0, tie: 0, none: 0 };
      views.forEach(function (v) { n[v.kind]++; });
      var parts = [];
      if (n.win) parts.push(D.author_entrant + " faster in " + n.win);
      if (n.loss) parts.push("the other tool faster in " + n.loss);
      if (n.tie) parts.push("too close to call in " + n.tie);
      if (n.none) parts.push("no verdict in " + n.none);
      var t = parts.join(", ");
      tally.textContent = "Of " + cs.length + " pair" + (cs.length > 1 ? "s" : "") + ": " + t + ".";
    }
    var tb = $("#cmp tbody"); tb.innerHTML = "";
    if (!cs.length) { var tr0 = el("tr"); tr0.appendChild(el("td", { colspan: "5", class: "empty" }, "The benchmark makes no paired comparison for this operation and key mode.")); tb.appendChild(tr0); }
    var LIMIT = 8;
    cs.forEach(function (c, i) {
      var v = views[i];
      var tr = el("tr", i >= LIMIT && !cmpAll ? { hidden: "" } : null);
      var w = el("td", { class: "verdict" });
      w.appendChild(el("span", { class: "vpill v-" + v.kind }, v.who));
      tr.appendChild(w);
      var by = el("td", { class: "ci by" });
      /* The link goes to the published line, which states the difference as A minus B. */
      var pub = "Published as " + c.result + "; A = " + c.a + ", B = " + c.b + (c.diff_ms == null ? "" : ", A minus B " + (c.diff_ms > 0 ? "+" : "") + c.diff_ms.toFixed(2) + " ms" + (c.ci95_ms ? " [" + c.ci95_ms[0].toFixed(2) + ", " + c.ci95_ms[1].toFixed(2) + "]" : ""));
      var a = srcLink(cmpWords(v), c.source); a.setAttribute("title", pub + " (" + c.source.path + " line " + c.source.line + ")");
      by.appendChild(a);
      if (v.ci) by.appendChild(el("span", { class: "cmp-ci" }, " 95% CI " + f2(v.ci[0]) + " to " + f2(v.ci[1]) + " ms"));
      tr.appendChild(by);
      tr.appendChild(el("td", { class: "id" }, v.me.id + " (" + f2(v.me.med) + ")"));
      tr.appendChild(el("td", { class: "id" }, v.them.id + " (" + f2(v.them.med) + ")"));
      tr.appendChild(el("td", null, label[c.section] || c.section));
      tb.appendChild(tr);
    });
    var more = $("#cmp-more"); more.innerHTML = "";
    if (cs.length > LIMIT) {
      var b = el("button", { type: "button", class: "btn small-btn", "aria-expanded": cmpAll ? "true" : "false", "aria-controls": "cmp" }, cmpAll ? "Show the first " + LIMIT : "Show all " + cs.length + " comparisons");
      b.addEventListener("click", function () { cmpAll = !cmpAll; renderCmp(); $("#cmp-more button").focus(); });
      more.appendChild(b);
    }
  }
  var cmpAll = false;
  var CMP_RULE = "Each row pairs one fastsecrets row with another row on the same machine and operation. A winner is named only when the paired difference's 95% interval excludes zero and the gap exceeds both 0.5 ms and 5% of the faster row's median; a smaller gap is too close to call. Rows that ran in different passes cannot be paired, so they get no verdict. Each result links to the published line.";

  /* ---------- entrants and drawer ---------- */
  function renderEntrants() {
    var ul = $("#entrant-list"); ul.innerHTML = "";
    var by = {};
    rowsFor(state.machine).forEach(function (r) { (by[r.tool] = by[r.tool] || []).push(r); });
    Object.keys(by).sort().forEach(function (t) { /* alphabetical: no order implied */
      var rs = by[t], li = el("li"), b = el("button", { type: "button", "aria-label": t + ": every result on " + machine().label });
      b.appendChild(badge(t));
      var tx = el("span"); var nmx = el("span", { class: "en" }, t === "floor" ? "floors (reference)" : t);
      tx.appendChild(nmx);
      if (rs[0].author) { tx.appendChild(document.createTextNode(" ")); tx.appendChild(authorTag()); }
      var nt = noteTag(rs[0]); if (nt) { tx.appendChild(document.createTextNode(" ")); tx.appendChild(nt); }
      tx.appendChild(el("span", { class: "es" }, rs.length + " rows, " + rs.filter(function (r) { return r.ranked; }).length + " ranked"));
      b.appendChild(tx);
      b.addEventListener("click", function () { openDrawer(t, state.machine, b); });
      li.appendChild(b); ul.appendChild(li);
    });
  }

  var drawerReturn = null, drawerMachine = null;
  function openDrawer(tool, mid, from) {
    var dlg = $("#drawer");
    drawerReturn = from || drawerReturn;
    drawerMachine = mid || state.machine;
    state.tool = tool;
    keepAnchor = false;
    var any = D.rows.filter(function (r) { return r.tool === tool && r.edition === edFor(r.machine) && views().some(function (m) { return m.id === r.machine; }); });
    if (!any.length) return;
    if (!any.some(function (r) { return r.machine === drawerMachine; })) drawerMachine = any[0].machine;
    $("#dr-mono").textContent = MONO[tool] || tool.slice(0, 2).toUpperCase();
    var h = $("#dr-title"); h.textContent = tool === "floor" ? "Floors (reference)" : tool;
    if (any[0].author) { h.appendChild(document.createTextNode(" ")); h.appendChild(authorTag()); }
    var lk = $("#dr-links"); lk.innerHTML = "";
    if (HOME[tool]) {
      var a = el("a", { href: HOME[tool] }, HOME[tool].replace(/^https:\/\//, "").replace(/\/$/, ""));
      if (tool === "fastsecrets") a.setAttribute("data-fastsecrets", "");
      lk.appendChild(a);
      if (tool === "fastsecrets") { var g = el("a", { href: FS_GITHUB, "data-fastsecrets": "" }, "GitHub"); lk.appendChild(g); }
    } else lk.appendChild(el("span", { class: "small" }, tool === "security" ? "The security command that ships with macOS." : tool === "floor" ? "Process-start floors: true, sh -c true, bash -c true and the shared child." : "No public home page."));
    var note = D.entrant_notes && D.entrant_notes[tool];
    if (note) {
      var np = el("span", { class: "dr-note" }); np.appendChild(el("span", { class: "tag tag-note" }, note.label));
      np.appendChild(document.createTextNode(" " + note.text + " ")); np.appendChild(el("a", { href: note.link }, note.link_label || "PROTOCOL.md, v0.4"));
      lk.appendChild(np);
    }
    var mb = $("#dr-machines"); mb.innerHTML = "";
    views().forEach(function (m) {
      if (!any.some(function (r) { return r.machine === m.id; })) return;
      var b = el("button", { type: "button", role: "radio", "aria-checked": m.id === drawerMachine ? "true" : "false" }, m.label + "  ·  " + m.edition);
      b.addEventListener("click", function () { openDrawer(tool, m.id); });
      mb.appendChild(b);
    });
    var mine = any.filter(function (r) { return r.machine === drawerMachine; });
    var cfgs = {}; mine.forEach(function (r) { cfgs[r.config] = r; });
    $("#dr-summary").textContent = "Edition " + edFor(drawerMachine) + ". " + machineOf(drawerMachine).heading + ". " + mine.length + " rows in " + Object.keys(cfgs).length + " configurations, " +
      mine.filter(function (r) { return r.ranked; }).length + " ranked. Each bar is on the scale of every row for that operation on this machine; the rank is among all of them.";
    var body = $("#dr-body"); body.innerHTML = "";
    D.ops.forEach(function (o) {
      var rs = mine.filter(function (r) { return r.op === o.id; }).sort(byMedian);
      if (!rs.length) return;
      var field = rowsFor(drawerMachine).filter(function (r) { return r.op === o.id; });
      var vals = field.map(function (r) { return r.median_ms; });
      var sc = mkScale(vals, useLog(vals), 70);
      var nRanked = field.filter(function (r) { return r.ranked; }).length;
      var sec = el("div", { class: "dr-op" });
      var hh = el("h3"); hh.appendChild(document.createTextNode(o.id)); hh.appendChild(el("span", null, nRanked + " ranked rows")); sec.appendChild(hh);
      var ul = el("ul", { class: "rows" });
      rs.forEach(function (r) {
        var li = rowNode(r, sc, { name: r.config, noWhisk: true });
        li.onclick = null;
        var clone = li.cloneNode(true); /* drops the open-drawer click handler; keeps the source link */
        clone.removeAttribute("aria-label");
        $$("a.val", clone).forEach(function (a) { a.tabIndex = 0; });
        if (!r.ranked && measured(r)) { var nr = el("div", { class: "small", style: "margin:-2px 0 4px 34px" }, nrInfo(r).label); ul.appendChild(clone); ul.appendChild(nr); }
        else ul.appendChild(clone);
      });
      sec.appendChild(ul); body.appendChild(sec);
    });
    writeHash();
    if (!dlg.open) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", ""); }
  }
  function closeDrawer() {
    var dlg = $("#drawer");
    if (dlg.open) dlg.close();
  }

  /* ---------- page ---------- */
  function isAnchor(h) { return h !== "" && h.indexOf("=") < 0; } /* #methodology, #top: a section, not a view */
  function readHash() {
    var h = location.hash.replace(/^#/, "");
    if (isAnchor(h)) { keepAnchor = true; return; }
    keepAnchor = false;
    state.edition = "latest"; state.tool = "";
    h.split("&").forEach(function (kv) {
      var p = kv.split("=");
      if (p.length === 2 && (p[0] === "machine" || p[0] === "op" || p[0] === "mode" || p[0] === "tool")) state[p[0]] = decodeURIComponent(p[1]);
      if (p.length === 2 && p[0] === "ed") state.edition = decodeURIComponent(p[1]);
    });
  }
  function writeHash() {
    if (keepAnchor) return;
    var h = "#machine=" + encodeURIComponent(state.machine) + "&op=" + encodeURIComponent(state.op) + "&mode=" + encodeURIComponent(state.mode) +
      (state.edition !== "latest" ? "&ed=" + encodeURIComponent(state.edition) : "") + (state.tool ? "&tool=" + encodeURIComponent(state.tool) : "");
    if (location.hash !== h) history.replaceState(null, "", h);
  }
  function scrollToAnchor() {
    var t = document.getElementById(location.hash.replace(/^#/, ""));
    if (t) t.scrollIntoView();
  }
  function renderView() { notes(); renderPodium(); renderBars(); renderBoard(); renderCmp(); renderTails(); renderModes(); renderMachines(); renderPar(); renderEntrants(); writeHash(); }
  function render() { fillControls(); renderView(); }

  function renderMethod(M) {
    var ol = $("#method-list");
    M.summary.forEach(function (p) { var li = el("li"); li.appendChild(el("h3", null, p[0])); li.appendChild(el("p", null, p[1])); ol.appendChild(li); });
  }
  function heroMeta() {
    var real = {}; D.machines.forEach(function (m) { if (m.id !== "vps-strict") real[m.id] = true; }); /* the strict view is a second reading of the same Linux sessions */
    real = Object.keys(real);
    var tools = {}; D.rows.forEach(function (r) { if (r.tool !== "floor") tools[r.tool] = true; });
    var ops = D.ops.filter(function (o) { return o.id !== "floor"; });
    var eds = D.editions.map(function (e) { return e.id + " (" + e.machines.filter(function (id) { return id !== "vps-strict"; }).map(function (id) { return D.machines.filter(function (m) { return m.id === id; })[0].label.split(" (")[0]; }).join(", ") + ")"; });
    $("#hero-meta").textContent = ["editions " + eds.join(" and "), Object.keys(tools).length + " tools", real.length + " machines", ops.length + " operations", D.comparisons.length + " paired verdicts", "data to " + D.data_date].join("  ·  ");
  }

  function wire() {
    $("#f-edition").addEventListener("change", function (e) { keepAnchor = false; state.edition = e.target.value; closeDrawer(); render(); });
    $("#f-machine").addEventListener("change", function (e) { keepAnchor = false; state.machine = e.target.value; render(); });
    $("#f-op").addEventListener("change", function (e) { keepAnchor = false; state.op = e.target.value; render(); });
    /* Mode radios are not rebuilt on their own change, so the analytics listener still finds their fieldset. */
    $("#f-mode").addEventListener("change", function (e) { if (e.target.name === "mode") { keepAnchor = false; state.mode = e.target.value; renderView(); } });
    window.addEventListener("hashchange", function () {
      var t = state.tool; readHash();
      if (keepAnchor) return; /* a section link: the browser scrolls; the view stays as it is */
      render(); if (state.tool && state.tool !== t) openDrawer(state.tool, state.machine);
    });
    $$("#board th button").forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.getAttribute("data-sort");
        if (state.sort === k) state.dir = -state.dir; else { state.sort = k; state.dir = 1; }
        renderBoard();
      });
    });
    $$("[data-layer]").forEach(function (i) { i.addEventListener("change", function () { layers[i.getAttribute("data-layer")] = i.checked; renderBars(); }); });
    $$("input[name=scale]").forEach(function (i) { i.addEventListener("change", function () { state.scale = i.value; renderBars(); renderModes(); renderMachines(); }); });
    $("#dr-close").addEventListener("click", closeDrawer);
    var dlg = $("#drawer");
    dlg.addEventListener("click", function (e) { if (e.target === dlg) closeDrawer(); }); /* backdrop click */
    dlg.addEventListener("close", function () {
      state.tool = ""; writeHash();
      if (drawerReturn && document.contains(drawerReturn)) drawerReturn.focus();
      drawerReturn = null;
    });
    document.addEventListener("scroll", hideTip, { passive: true });
  }

  function fail(msg) {
    var tb = $("#board-main"); tb.innerHTML = "";
    var tr = el("tr"), td = el("td", { colspan: "10", class: "empty" }, msg);
    tr.appendChild(td); tb.appendChild(tr);
    $("#chart-bars").textContent = msg;
  }

  if (/[?&]export\b/.test(location.search)) document.documentElement.classList.add("export");
  readHash();
  Promise.all([fetch("data/index.json"), fetch("data/methodology.json")]).then(function (rs) {
    rs.forEach(function (r) { if (!r.ok) throw new Error(r.url + ": HTTP " + r.status); });
    return Promise.all(rs.map(function (r) { return r.json(); }));
  }).then(function (all) {
    D = all[0];
    $("#edition-label").textContent = D.editions.map(function (e) { return e.id; }).join(" · ");
    $("#hero-date").textContent = "data to " + D.data_date;
    heroMeta();
    renderMethod(all[1]);
    wire();
    render();
    if (state.tool) openDrawer(state.tool, state.machine);
    if (keepAnchor) scrollToAnchor(); /* the section moved while the data loaded */
    if (document.documentElement.classList.contains("export")) {
      /* Static images (scripts/render-charts.py): name the benchmark and where the live, interactive chart is. */
      $$("figure.fig").forEach(function (f) { f.insertBefore(el("p", { class: "export-head" }, "secrets-index  \u00B7  secrets-index.abediaz.ai"), f.firstChild); });
    }
    document.documentElement.setAttribute("data-ready", "1");
  }).catch(function (e) { fail("Could not load the data: " + e.message); });
})();
