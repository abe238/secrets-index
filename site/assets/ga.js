/* Visit counting for this website (Google Analytics). This file is only on the website: the benchmark, its data
   and its scripts do not contain it and send nothing.
   It loads Google's script only on the live site, and not at all when the browser asks not to be tracked
   (Global Privacy Control or Do Not Track) or is driven by automation. */
(function () {
  var ID = "G-E1R1D1PJFE";
  var LIVE_HOST = "secrets-index.abediaz.ai";
  if (location.hostname !== LIVE_HOST) return;
  if (navigator.webdriver === true) return;
  if (navigator.globalPrivacyControl === true) return;
  if (navigator.doNotTrack === "1" || window.doNotTrack === "1") return;

  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  window.gtag("config", ID);
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
  document.head.appendChild(s);

  function send(name, params) { try { window.gtag("event", name, params || {}); } catch (e) {} }

  /* Where on the page a click happened: the nearest section, or the header or footer. */
  function place(el) {
    var sec = el.closest("[data-ga-place], section[id], header, footer, nav, dialog[id]");
    if (!sec) return "page";
    return sec.getAttribute("data-ga-place") || sec.id || sec.tagName.toLowerCase();
  }

  function start() {
    var REPO = "https://github.com/abe238/secrets-index";
    document.addEventListener("click", function (ev) {
      var t = ev.target;
      if (!t || !t.closest) return;
      var a = t.closest("a[href]");
      if (!a) return;
      var href = a.getAttribute("href");
      if (a.hasAttribute("data-request-tool")) send("request_tool", { location: place(a) });
      /* fastsecrets links count as repo_click (a key event), told apart by location: "fastsecrets-<place>". */
      else if (a.hasAttribute("data-fastsecrets")) send("repo_click", { location: "fastsecrets-" + place(a) });
      else if (a.hasAttribute("data-file")) send("data_download", { file: a.getAttribute("data-file") });
      else if (a.hasAttribute("data-hf-dataset")) send("dataset_click", { location: place(a) });
      else if (href === REPO) send("repo_click", { location: place(a) });
    });
    /* Filters: every control that changes the table carries data-filter with the filter's name. */
    document.addEventListener("change", function (ev) {
      var t = ev.target;
      if (!t || !t.closest) return;
      var f = t.closest("[data-filter]");
      if (f) send("filter_change", { filter: f.getAttribute("data-filter"), value: String(t.value) });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
