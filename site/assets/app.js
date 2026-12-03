/* secrets-index leaderboard. Plain JS, no build step. Reads data/index.json and data/methodology.json. */
(function () {
  "use strict";
  var D = null;
  var state = { machine: "m5", op: "get1", mode: "all", sort: "median_ms", dir: 1 };
  var MODE_SECTIONS = {
    software: ["soft", "soft-vs-keychain", "soft-vs-other"],
    chip: ["chip", "chip-vs-cache", "anchor"],
    keychain: ["soft-vs-keychain"],
    other: ["soft-vs-other"],
    floor: []
  };

  function $(sel) { return document.querySelector(sel); }
  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (text != null) e.textContent = text;
    return e;
  }
  function f2(x) { return x == null ? "-" : x.toFixed(2); }
  function src(s) { return D.source_base + s.path + "#L" + s.line; }
  function srcLink(text, s) { var a = el("a", { href: src(s), title: s.path + " line " + s.line }, text); return a; }

  function readHash() {
    var h = location.hash.replace(/^#/, "");
    h.split("&").forEach(function (kv) {
      var p = kv.split("=");
      if (p.length === 2 && (p[0] === "machine" || p[0] === "op" || p[0] === "mode")) state[p[0]] = decodeURIComponent(p[1]);
    });
  }
  function writeHash() {
    var h = "#machine=" + encodeURIComponent(state.machine) + "&op=" + encodeURIComponent(state.op) + "&mode=" + encodeURIComponent(state.mode);
    if (location.hash !== h) history.replaceState(null, "", h);
  }

  function machine() { return D.machines.filter(function (m) { return m.id === state.machine; })[0]; }
  function rowsFor(mid) { return D.rows.filter(function (r) { return r.machine === mid; }); }

  function fillControls() {
    if (!D.machines.some(function (m) { return m.id === state.machine; })) state.machine = D.machines[0].id;
    var ms = $("#f-machine");
    ms.innerHTML = "";
    D.machines.forEach(function (m) { var o = el("option", { value: m.id }, m.label); ms.appendChild(o); });
    ms.value = state.machine;

    var present = {};
    rowsFor(state.machine).forEach(function (r) { present[r.op] = true; });
    var ops = D.ops.filter(function (o) { return present[o.id]; });
    if (!present[state.op]) state.op = ops[0].id;
    var os = $("#f-op");
    os.innerHTML = "";
    ops.forEach(function (o) { os.appendChild(el("option", { value: o.id }, o.id)); });
    os.value = state.op;

    var modes = {};
    rowsFor(state.machine).forEach(function (r) { modes[r.mode] = true; });
    if (state.mode !== "all" && !modes[state.mode]) state.mode = "all";
    var seg = $("#f-mode");
    seg.innerHTML = "";
    [{ id: "all", label: "All" }].concat(D.modes.filter(function (m) { return modes[m.id]; })).forEach(function (m) {
      var lab = el("label");
      var inp = el("input", { type: "radio", name: "mode", value: m.id });
      if (m.id === state.mode) inp.checked = true;
      lab.appendChild(inp);
      lab.appendChild(document.createTextNode(m.label));
      seg.appendChild(lab);
    });
  }

  function notes() {
    var m = machine();
    var t = m.heading + ". Sessions used: " + m.sessions_used + " of " + m.sessions_recorded + ".";
    if (m.id === "vps") t += " The strict view is the next machine option; the protocol requires both.";
    if (m.id === "vps-strict") t += " Main-session rows here are unranked; par20 and cold come from their own sessions.";
    if (!m.has_chip) t += " No chip rows: there is no Secure Enclave on Linux.";
    $("#machine-note").textContent = t;
    var op = D.ops.filter(function (o) { return o.id === state.op; })[0];
    $("#op-note").textContent = state.op + ": " + (op ? op.description : "");
    var mode = D.modes.filter(function (x) { return x.id === state.mode; })[0];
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

  function renderBoard() {
    var rows = rowsFor(state.machine).filter(function (r) {
      return r.op === state.op && (state.mode === "all" || r.mode === state.mode);
    }).sort(sorter);
    var tb = $("#board tbody");
    tb.innerHTML = "";
    if (!rows.length) {
      var tr = el("tr"), td = el("td", { colspan: "10", class: "empty" }, "No rows for this machine, operation and key mode.");
      tr.appendChild(td); tb.appendChild(tr);
    }
    rows.forEach(function (r) {
      var tr = el("tr", r.ranked ? null : { class: "unranked" });
      tr.appendChild(el("td", { class: "num" }, r.rank == null ? "-" : String(r.rank)));
      var idc = el("td", { class: "id" }, r.id);
      if (r.author) { idc.appendChild(document.createTextNode(" ")); idc.appendChild(el("span", { class: "tag", title: "Written by the benchmark's author" }, "author")); }
      tr.appendChild(idc);
      tr.appendChild(el("td", null, r.key_at_rest));
      tr.appendChild(el("td", null, r.resident));
      [[f2(r.median_ms)], [f2(r.min_session_median_ms) + ".." + f2(r.max_session_median_ms)], [f2(r.p90_ms)], [f2(r.p99_ms)],
       [r.failures + "/" + r.attempts]].forEach(function (v) {
        var td = el("td", { class: "num" });
        td.appendChild(srcLink(v[0], r.source));
        tr.appendChild(td);
      });
      tr.appendChild(el("td", null, r.ranked ? "yes" : "no: " + r.not_ranked_because.join("; ")));
      tb.appendChild(tr);
    });
    Array.prototype.forEach.call(document.querySelectorAll("#board th button"), function (b) {
      var k = b.getAttribute("data-sort");
      b.setAttribute("aria-sort", k === state.sort ? (state.dir === 1 ? "ascending" : "descending") : "none");
    });
  }

  function renderCmp() {
    var secs = state.mode === "all" ? null : MODE_SECTIONS[state.mode];
    var label = {};
    D.sections.forEach(function (s) { label[s.id] = s.label; });
    var cs = D.comparisons.filter(function (c) {
      return c.machine === state.machine && c.op === state.op && (!secs || secs.indexOf(c.section) >= 0);
    });
    var tb = $("#cmp tbody");
    tb.innerHTML = "";
    if (!cs.length) {
      var tr = el("tr"), td = el("td", { colspan: "5", class: "empty" }, "The benchmark makes no paired comparison for this operation and key mode.");
      tr.appendChild(td); tb.appendChild(tr);
    }
    cs.forEach(function (c) {
      var tr = el("tr");
      tr.appendChild(el("td", { class: "id" }, c.a + " (" + f2(c.a_median_ms) + ")"));
      tr.appendChild(el("td", { class: "id" }, c.b + " (" + f2(c.b_median_ms) + ")"));
      var ci = el("td", { class: "num ci" });
      var txt = c.diff_ms == null ? "-" : (c.diff_ms > 0 ? "+" : "") + c.diff_ms.toFixed(2) +
        (c.ci95_ms ? " [" + c.ci95_ms[0].toFixed(2) + ", " + c.ci95_ms[1].toFixed(2) + "]" : "");
      ci.appendChild(srcLink(txt, c.source));
      tr.appendChild(ci);
      var cls = c.final === "win" || c.final === "LOSS" ? (c.final === "win" ? "res-good" : "res-bad") : "";
      var rs = el("td", cls ? { class: "ci " + cls } : { class: "ci" });
      rs.appendChild(srcLink(c.result, c.source));
      tr.appendChild(rs);
      tr.appendChild(el("td", null, label[c.section] || c.section));
      tb.appendChild(tr);
    });
  }

  function render() { fillControls(); notes(); renderBoard(); renderCmp(); writeHash(); }

  function renderMethod(M) {
    var dl = $("#method-list");
    M.summary.forEach(function (p) { dl.appendChild(el("dt", null, p[0])); dl.appendChild(el("dd", null, p[1])); });
  }

  function wire() {
    $("#f-machine").addEventListener("change", function (e) { state.machine = e.target.value; render(); });
    $("#f-op").addEventListener("change", function (e) { state.op = e.target.value; render(); });
    /* Mode radios are not rebuilt on their own change, so the analytics listener still finds their fieldset. */
    $("#f-mode").addEventListener("change", function (e) {
      if (e.target.name === "mode") { state.mode = e.target.value; notes(); renderBoard(); renderCmp(); writeHash(); }
    });
    window.addEventListener("hashchange", function () { readHash(); render(); });
    Array.prototype.forEach.call(document.querySelectorAll("#board th button"), function (b) {
      b.addEventListener("click", function () {
        var k = b.getAttribute("data-sort");
        if (state.sort === k) state.dir = -state.dir; else { state.sort = k; state.dir = 1; }
        renderBoard();
      });
    });
  }

  function fail(msg) {
    var tb = $("#board tbody");
    tb.innerHTML = "";
    var tr = el("tr"), td = el("td", { colspan: "10", class: "empty" }, msg);
    tr.appendChild(td); tb.appendChild(tr);
  }

  readHash();
  Promise.all([fetch("data/index.json"), fetch("data/methodology.json")]).then(function (rs) {
    rs.forEach(function (r) { if (!r.ok) throw new Error(r.url + ": HTTP " + r.status); });
    return Promise.all(rs.map(function (r) { return r.json(); }));
  }).then(function (all) {
    D = all[0];
    $("#edition-label").textContent = D.edition;
    renderMethod(all[1]);
    wire();
    render();
  }).catch(function (e) { fail("Could not load the data: " + e.message); });
})();
