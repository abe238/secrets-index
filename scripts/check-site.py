#!/usr/bin/env python3
"""Check the leaderboard in real browsers against site/data/index.json.

Usage (any Python that has Playwright installed):
    python3 scripts/check-site.py [--browsers chrome,webkit]

Builds the site with scripts/build-site.sh into a temp dir, serves it on 127.0.0.1 and checks:
  - every machine and operation pair: each table row's numbers equal index.json, each chart row's median label
    equals index.json, and chart dots or bars move right as the median grows (labels alone could hide wrong lengths)
  - not-ranked rows say so in the table and the chart; not-measured rows sit in their own collapsed group
  - no page-level sideways scroll at 1440, 1024 and 390 px, light and dark; no console errors
  - sorting sets aria-sort on the <th>; the drawer opens from a chart row, Escape closes it and focus returns
  - the analytics contract in assets/ga.js: filters fire native change events inside [data-filter] (also when a
    legend entry sets the mode), and the request-a-tool, download, repo and fastsecrets links carry their markers
Exits non-zero on the first class of failure, after printing every failure found.
"""
import argparse
import decimal
import functools
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = []


def bad(msg):
    FAIL.append(msg)
    print("FAIL", msg)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def f2(x):
    return "-" if x is None else fix2(x)


def fix2(x):
    """JavaScript's x.toFixed(2): the exact binary value, a tie rounded away from zero (Python's "%.2f" rounds a tie
    to even, so 7.125 gives 7.12 here and 7.13 in the page)."""
    return str(decimal.Decimal(x).quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP))


def check_view(page, D, edition, machine, op, tag):
    h = "#machine=%s&op=%s&mode=all&ed=%s" % (machine, op, edition)
    page.evaluate("h => { location.hash = h }", h)
    page.wait_for_function("h => location.hash === h && document.querySelector('#f-op').value === %r" % op, arg=h)
    if not page.text_content("#machine-note").startswith("Edition %s " % edition):
        bad("%s %s/%s/%s: machine note does not name the edition: %r" % (tag, edition, machine, op, page.text_content("#machine-note")[:60]))
    want = [r for r in D["rows"] if r["machine"] == machine and r["op"] == op and r["edition"] == edition]
    byid = {r["id"]: r for r in want}
    # Table: measured rows in the main body, not-measured rows in their own group.
    got = page.evaluate("""() => Array.from(document.querySelectorAll('#board-main tr, #board-nm tr')).map(tr => ({
        id: tr.querySelector('.rid') ? tr.querySelector('.rid').textContent : null,
        group: tr.parentElement.id,
        cells: Array.from(tr.querySelectorAll('td')).map(td => td.textContent.trim()),
        links: Array.from(tr.querySelectorAll('td.num a')).map(a => a.getAttribute('href'))
    }))""")
    ids = [g["id"] for g in got]
    if sorted(i for i in ids if i) != sorted(byid):
        bad("%s %s/%s: table rows %s != data %s" % (tag, machine, op, len(ids), len(byid)))
    for g in got:
        r = byid.get(g["id"])
        if not r:
            continue
        c = g["cells"]
        if r["median_ms"] is None:
            if g["group"] != "board-nm":
                bad("%s %s: not-measured row outside its group" % (tag, r["id"]))
            if "Not measured" not in c[-1]:
                bad("%s %s: not-measured label missing: %s" % (tag, r["id"], c[-1]))
            continue
        exp = [f2(r["median_ms"]), f2(r["min_session_median_ms"]) + ".." + f2(r["max_session_median_ms"]),
               f2(r["p90_ms"]), f2(r["p99_ms"]), "%d/%d" % (r["failures"], r["attempts"])]
        if c[4:9] != exp:
            bad("%s %s: table %s != %s" % (tag, r["id"], c[4:9], exp))
        if c[0] != ("" if r["rank"] is None else str(r["rank"])):
            bad("%s %s: rank %r != %r" % (tag, r["id"], c[0], r["rank"]))
        src = D["source_base"] + r["source"]["path"] + "#L%d" % r["source"]["line"]
        if any(h != src for h in g["links"]) or len(g["links"]) != 5:
            bad("%s %s: source links %s != %s" % (tag, r["id"], g["links"], src))
        if r["ranked"] != (c[-1] == "ranked"):
            bad("%s %s: ranked cell %r but ranked=%s" % (tag, r["id"], c[-1], r["ranked"]))
    # Main chart: label numbers and positions.
    rows = page.evaluate("""() => Array.from(document.querySelectorAll('#chart-bars .crow')).map(li => {
        const m = li.querySelector('.dot, .bar'), v = li.querySelector('a.val'), t = li.querySelector('.track').getBoundingClientRect();
        let x = null;
        if (m) { const b = m.getBoundingClientRect(); x = m.classList.contains('dot') ? b.left + b.width / 2 - t.left : b.right - t.left; }
        return { id: li.dataset.row, val: v ? v.textContent : null, x: x, unranked: li.classList.contains('unranked'),
                 rk: li.querySelector('.rk').textContent };
    })""")
    if sorted(r["id"] for r in rows) != sorted(byid):
        bad("%s %s/%s: chart rows differ from data" % (tag, machine, op))
    last = None
    for c in rows:
        r = byid.get(c["id"])
        if not r:
            continue
        if r["median_ms"] is None:
            if c["x"] is not None:
                bad("%s %s: not-measured row has a mark" % (tag, r["id"]))
            continue
        if not c["val"] or not c["val"].startswith(f2(r["median_ms"])):
            bad("%s %s: chart label %r != %s" % (tag, r["id"], c["val"], f2(r["median_ms"])))
        if c["unranked"] == r["ranked"] or c["rk"] != (str(r["rank"]) if r["ranked"] else "-"):
            bad("%s %s: chart ranked marking wrong" % (tag, r["id"]))
        if last is not None and (r["median_ms"] > last[0] + 1e-9) and c["x"] + 0.5 < last[1]:
            bad("%s %s: mark at %.1f left of a faster row at %.1f" % (tag, r["id"], c["x"], last[1]))
        last = (r["median_ms"], c["x"])
    # No link whose text is a bare dash, no "0/0" anywhere on the page.
    dead = page.evaluate("""() => Array.from(document.querySelectorAll('a')).filter(a => /^[-\\u2013\\u2014]?$/.test(a.textContent.trim())
        && !a.querySelector('img')).map(a => a.outerHTML.slice(0, 80)).concat(
        Array.from(document.querySelectorAll('td, .val')).filter(e => /(^|\\s)0\\/0(\\s|$)/.test(e.textContent)).map(e => e.textContent))""")
    if dead:
        bad("%s %s/%s: dash links or 0/0 cells %s" % (tag, machine, op, dead[:3]))
    # Podium: the top three ranked rows of the view.
    top = sorted([r for r in want if r["ranked"]], key=lambda r: r["rank"])[:3]
    pod = page.evaluate("() => Array.from(document.querySelectorAll('#podium .pid')).map(e => [e.textContent, e.parentElement.querySelector('.pval').firstChild.textContent])")
    if pod != [[r["id"], f2(r["median_ms"])] for r in top]:
        bad("%s %s/%s: podium %s" % (tag, machine, op, pod))
    # Small multiples and the steadiness chart: every label against the data.
    for rid, val in page.evaluate("() => Array.from(document.querySelectorAll('#chart-modes .crow')).map(li => [li.dataset.row, li.querySelector('a.val').textContent])"):
        if rid not in byid or f2(byid[rid]["median_ms"]) != val:
            bad("%s modes %s: label %r" % (tag, rid, val))
    for mid, ed, head, rid, val in page.evaluate("""() => Array.from(document.querySelectorAll('#chart-machines .mini')).flatMap(p =>
            Array.from(p.querySelectorAll('.crow')).map(li => [p.dataset.machine, p.dataset.edition, p.querySelector('h4').textContent,
            li.dataset.row, li.querySelector('a.val').textContent]))"""):
        if ed not in head:
            bad("%s machines panel %r does not name its edition %s" % (tag, head, ed))
        if not any(x["id"] == rid and x["machine"] == mid and x["edition"] == ed and f2(x["median_ms"]) == val for x in D["rows"]):
            bad("%s machines %s on %s %s: label %r" % (tag, rid, mid, ed, val))
    for rid, val in page.evaluate("() => Array.from(document.querySelectorAll('#chart-tails .crow')).map(li => [li.dataset.row, li.querySelector('a.val').textContent])"):
        r = byid[rid]
        if val != "p99 %.2f×" % (r["p99_ms"] / r["median_ms"]):
            bad("%s tails %s: %r" % (tag, rid, val))
    # Paired comparisons, including the rows behind "Show all".
    cs = [c for c in D["comparisons"] if c["machine"] == machine and c["op"] == op and c["edition"] == edition]
    got = page.evaluate("() => Array.from(document.querySelectorAll('#cmp tbody tr')).map(tr => Array.from(tr.children).map(td => td.textContent))")
    # The table names the winner in words, puts the author's row first, and states the gap as a positive number;
    # each of those must follow from the published result, rows and difference.
    exp = []
    for c in cs:
        author_a = c["a"].split(".")[0] == D["author_entrant"] or c["b"].split(".")[0] != D["author_entrant"]
        me, them = ((c["a"], c["a_median_ms"]), (c["b"], c["b_median_ms"])) if author_a else ((c["b"], c["b_median_ms"]), (c["a"], c["a_median_ms"]))
        same = me[0].split(".")[0] == them[0].split(".")[0]
        nm = (lambda i: i.rsplit(".", 1)[0]) if same else (lambda i: i.split(".")[0])
        if c["result"] in ("A faster", "B faster"):
            win = c["a"] if c["result"] == "A faster" else c["b"]
            pill, gap = nm(win) + " faster", "by %s ms" % f2(abs(c["diff_ms"]))
        elif c["result"] in ("tie", "tied"):
            pill, gap = "Too close to call", "Gap %s ms" % f2(abs(c["diff_ms"]))
        elif c["result"] == "no paired comparison":
            pill, gap = "No verdict", "different passes"
        elif c["result"] == "inconclusive":
            pill, gap = "No verdict", "too wide"
        elif c["result"].startswith("unresolved"):
            pill, gap = "No verdict yet", "Fewer than 5 sessions"
        else:
            pill, gap = c["result"], ""
        exp.append((pill, gap, "%s (%s)" % (me[0], f2(me[1])), "%s (%s)" % (them[0], f2(them[1]))))
    ok = len(got) == len(exp) and all(g[0] == e[0] and e[1] in g[1] and g[2] == e[2] and g[3] == e[3] for g, e in zip(got, exp))
    if cs and not ok:
        bad("%s %s/%s: comparisons differ from data" % (tag, machine, op))


def layout(page, w, tag):
    """Table layout regressions found by eye once: each now fails the run."""
    L = page.evaluate("""() => {
        const sc = document.querySelector('#board').closest('.table-scroll');
        const rows = Array.from(document.querySelectorAll('#board-main tr'));
        const overlap = rows.filter(tr => { const t = tr.querySelector('td.id .tag'), c = tr.querySelector('td.id');
            return t && t.getBoundingClientRect().right > c.getBoundingClientRect().right + 1; }).length;
        const first = rows[0] ? Array.from(rows[0].children).slice(0, 2).reduce((a, td) => a + td.getBoundingClientRect().width, 0) : 0;
        return { sw: sc.scrollWidth, cw: sc.clientWidth, heights: Array.from(new Set(rows.map(tr => Math.round(tr.getBoundingClientRect().height)))),
                 overlap: overlap, pinned: first };
    }""")
    if L["overlap"]:
        bad("%s: %d author tags run past the row-name cell" % (tag, L["overlap"]))
    if w >= 1024 and max(L["heights"] or [0]) - min(L["heights"] or [0]) > 1:  # 1px: subpixel rounding
        bad("%s: table rows of different heights %s" % (tag, L["heights"]))
    # Known: the run1-masked views (38-character row ids plus an author tag) are about 20px wider than the panel and
    # scroll inside it. Anything wider fails.
    if w >= 1280 and L["sw"] > L["cw"] + 24:
        bad("%s: table wider than its panel (%d > %d)" % (tag, L["sw"], L["cw"]))
    if w <= 760 and L["pinned"] > 0.6 * L["cw"]:
        bad("%s: pinned columns take %d of %d px" % (tag, L["pinned"], L["cw"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browsers", default="chrome,webkit")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    D = json.load(open(os.path.join(REPO, "site", "data", "index.json")))
    pairs = sorted({(r["edition"], r["machine"], r["op"]) for r in D["rows"]})
    with tempfile.TemporaryDirectory() as tmp:
        site = os.path.join(tmp, "site")
        subprocess.run(["bash", os.path.join(REPO, "scripts", "build-site.sh"), site], check=True, stdout=subprocess.DEVNULL)
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=site))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = "http://127.0.0.1:%d/index.html" % srv.server_address[1]
        try:
            with sync_playwright() as p:
                for bname in args.browsers.split(","):
                    browser = p.webkit.launch() if bname == "webkit" else p.chromium.launch(channel="chrome") if bname == "chrome" else p.chromium.launch()
                    for w in (1440, 1024, 390):
                        for scheme in ("light", "dark"):
                            tag = "%s %d %s" % (bname, w, scheme)
                            ctx = browser.new_context(viewport={"width": w, "height": 900}, color_scheme=scheme, has_touch=(w == 390))
                            page = ctx.new_page()
                            errs = []
                            page.on("pageerror", lambda e: errs.append(str(e)))
                            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                            page.goto(url + "#machine=m5&op=get1&mode=all")
                            page.wait_for_selector("html[data-ready]", timeout=15000)
                            views = pairs if (w == 1440 and scheme == "light") else [
                                ("v0.4", "m5", "get1"), ("v0.4", "m5", "run1"), ("v0.3.1", "m5", "get1"), ("v0.3.1", "vps", "get1"),
                                ("v0.3.1", "air", "par20"), ("v0.3.1", "vps-strict", "dump")]
                            for e, m, o in views:
                                check_view(page, D, e, m, o, tag)
                                layout(page, w, "%s %s/%s/%s" % (tag, e, m, o))
                                sw = page.evaluate("document.documentElement.scrollWidth")
                                if sw > w:
                                    bad("%s %s/%s/%s: page scrolls sideways (%d > %d)" % (tag, e, m, o, sw, w))
                            if errs:
                                bad("%s: console errors %s" % (tag, errs))
                            ctx.close()
                    interactions(browser, url, D, bname)
                    browser.close()
        finally:
            srv.shutdown()
    print("checked %d edition/machine/operation views, %d rows" % (len(pairs), len(D["rows"])))
    if FAIL:
        sys.exit("%d failures" % len(FAIL))
    print("all checks passed")


def interactions(browser, url, D, bname):
    tag = bname + " interactions"
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    page.goto(url + "#machine=m5&op=get1&mode=all")
    page.wait_for_selector("html[data-ready]")
    # Record what ga.js would send: it listens on document for change events inside [data-filter].
    page.evaluate("""() => { window.__ev = []; document.addEventListener('change', e => {
        const f = e.target.closest && e.target.closest('[data-filter]'); if (f) window.__ev.push([f.dataset.filter, String(e.target.value)]); }); }""")
    page.select_option("#f-machine", "air")
    page.select_option("#f-op", "get5")
    page.click("#f-mode label.m-chip")
    page.click("[data-legend] button.m-software")
    ev = page.evaluate("window.__ev")
    if ev != [["machine", "air"], ["op", "get5"], ["mode", "chip"], ["mode", "software"]]:
        bad("%s: filter events %s" % (tag, ev))
    if page.evaluate("location.hash") != "#machine=air&op=get5&mode=software":
        bad("%s: hash %s" % (tag, page.evaluate("location.hash")))
    # Sorting: aria-sort lives on the th.
    page.click("#board th button[data-sort=p99_ms]")
    if page.get_attribute("#board th:has(button[data-sort=p99_ms])", "aria-sort") != "ascending":
        bad("%s: aria-sort after one click" % tag)
    page.click("#board th button[data-sort=p99_ms]")
    if page.get_attribute("#board th:has(button[data-sort=p99_ms])", "aria-sort") != "descending":
        bad("%s: aria-sort after two clicks" % tag)
    vals = page.evaluate("Array.from(document.querySelectorAll('#board-main tr')).map(tr => parseFloat(tr.children[7].textContent))")
    if vals != sorted(vals, reverse=True):
        bad("%s: p99 sort order %s" % (tag, vals))
    # Drawer from a chart row by keyboard, Escape closes, focus returns.
    page.focus("#chart-bars .crow")
    page.keyboard.press("ArrowDown")
    focused = page.evaluate("document.activeElement.dataset.row")
    page.keyboard.press("Enter")
    page.wait_for_function("document.querySelector('#drawer').open")
    tool = focused.split(".")[0]
    if tool not in page.text_content("#dr-title"):
        bad("%s: drawer title %r for %s" % (tag, page.text_content("#dr-title"), focused))
    page.keyboard.press("Escape")
    page.wait_for_function("!document.querySelector('#drawer').open")
    if page.evaluate("document.activeElement.dataset.row") != focused:
        bad("%s: focus did not return to the row" % tag)
    # Link markers ga.js relies on.
    req = page.evaluate("Array.from(document.querySelectorAll('a[data-request-tool]')).map(a => a.href)")
    if not req or any(h != "https://github.com/abe238/secrets-index/issues/new?template=request-a-tool.yml" for h in req):
        bad("%s: request-a-tool links %s" % (tag, req))
    files = page.evaluate("Array.from(document.querySelectorAll('a[data-file]')).map(a => [a.dataset.file, a.getAttribute('href'), a.hasAttribute('download')])")
    for f, h, dl in files:
        if h != "data/" + f or not dl:
            bad("%s: download link %s %s" % (tag, f, h))
        if page.evaluate("u => fetch(u).then(r => r.status)", h) != 200:
            bad("%s: %s does not load" % (tag, h))
    if not page.evaluate("Array.from(document.querySelectorAll('a')).some(a => a.getAttribute('href') === 'https://github.com/abe238/secrets-index')"):
        bad("%s: no exact repo link" % tag)
    fs = page.evaluate("Array.from(document.querySelectorAll('.topbar a[data-fastsecrets]')).map(a => a.href)")
    if "https://fastsecrets.abediaz.ai/" not in fs or "https://github.com/abe238/fastsecrets" not in fs:
        bad("%s: fastsecrets top-bar links %s" % (tag, fs))
    foot = page.evaluate("document.querySelector('footer.foot p').innerHTML")
    if foot != 'Made by <a href="https://abediaz.com">abe238</a>.':
        bad("%s: footer %r" % (tag, foot))
    more_interactions(page, D, tag)
    editions(page, D, tag)
    ctx.close()
    anchors(browser, url, tag)
    # A shared link with &tool= opens that entrant's drawer on load.
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    page.goto(url + "#machine=air&op=get1&mode=all&tool=rage")
    page.wait_for_selector("html[data-ready]")
    if not page.evaluate("document.querySelector('#drawer').open") or "rage" not in page.text_content("#dr-title"):
        bad("%s: &tool= deep link did not open the drawer" % tag)
    ctx.close()


def more_interactions(page, D, tag):
    page.evaluate("h => { location.hash = h }", "#machine=m5&op=get1&mode=all")
    page.wait_for_function("document.querySelector('#f-op').value === 'get1' && document.querySelector('#f-machine').value === 'm5'")
    # Layer toggles hide and show their marks.
    for layer, sel in (("p90", ".tick90"), ("p99", ".tick99"), ("unranked", ".crow.unranked")):
        page.click("label:has(input[data-layer=%s])" % layer)  # the input is visually hidden; people click its label
        if page.locator("#chart-bars %s" % sel).first.is_visible():
            bad("%s: %s still visible after unchecking" % (tag, layer))
        page.click("label:has(input[data-layer=%s])" % layer)
        if not page.locator("#chart-bars %s" % sel).first.is_visible():
            bad("%s: %s hidden after checking" % (tag, layer))
    # Scale switch: linear draws bars, log draws dots.
    page.click("label:has(input[name=scale][value=linear])")
    if page.locator("#chart-bars .bar").count() == 0 or page.locator("#chart-bars .dot").count() != 0:
        bad("%s: linear scale did not draw bars" % tag)
    page.click("label:has(input[name=scale][value=log])")
    if page.locator("#chart-bars .dot").count() == 0:
        bad("%s: log scale did not draw dots" % tag)
    # "why" opens the full reasons of a not-ranked row.
    s = page.locator("#board-main .nr summary").first
    s.click()
    if not page.locator("#board-main .nr details[open] li").first.is_visible():
        bad("%s: why did not open the reasons" % tag)
    s.click()
    # The not-measured group starts collapsed and opens on click.
    nm = [r for r in D["rows"] if r["median_ms"] is None]
    if nm:
        r = nm[0]
        page.evaluate("h => { location.hash = h }", "#machine=%s&op=%s&mode=all&ed=%s" % (r["machine"], r["op"], r["edition"]))
        page.wait_for_function("op => document.querySelector('#f-op').value === op", arg=r["op"])
        if page.is_visible("#board-nm tr"):
            bad("%s: not-measured group open by default" % tag)
        page.click("#board-nm-head button")
        if not page.is_visible("#board-nm tr") or page.get_attribute("#board-nm-head button", "aria-expanded") != "true":
            bad("%s: not-measured group did not open" % tag)
        page.click("#board-nm-head button")
    # Show all comparisons.
    page.evaluate("h => { location.hash = h }", "#machine=m5&op=get1&mode=all&ed=v0.3.1")
    page.wait_for_function("document.querySelector('#f-op').value === 'get1' && document.querySelector('#f-machine').value === 'm5' && location.hash.indexOf('ed=v0.3.1') > 0")
    n = len([c for c in D["comparisons"] if c["machine"] == "m5" and c["op"] == "get1" and c["edition"] == "v0.3.1"])
    if n > 8:
        page.click("#cmp-more button")
        if page.locator("#cmp tbody tr:visible").count() != n:
            bad("%s: show all comparisons shows %d of %d" % (tag, page.locator("#cmp tbody tr:visible").count(), n))
        page.click("#cmp-more button")
    # Podium, entrant and scatter clicks open the drawer; the machine switch and a backdrop click work.
    for sel in ("#podium button", "#entrant-list button", "#chart-par .pt"):
        page.locator(sel).first.scroll_into_view_if_needed()
        page.locator(sel).first.click()
        page.wait_for_function("document.querySelector('#drawer').open")
        page.keyboard.press("Escape")
        page.wait_for_function("!document.querySelector('#drawer').open")
    page.locator("#podium button").first.click()
    page.wait_for_function("document.querySelector('#drawer').open")
    btns = page.locator("#dr-machines button")
    if btns.count() > 1:
        btns.nth(1).click()
        if btns.nth(1).get_attribute("aria-checked") != "true":
            bad("%s: drawer machine switch" % tag)
    page.mouse.click(5, 5)  # the backdrop: outside the dialog box
    page.wait_for_function("!document.querySelector('#drawer').open", timeout=3000)



def editions(page, D, tag):
    """The default view is the newest edition of each machine; the switcher changes it and fires a filter event."""
    newest = {}
    for m in D["machines"]:
        newest.setdefault(m["id"], m["edition"])
    page.evaluate("h => { location.hash = h }", "#machine=m5&op=get1&mode=all")
    page.wait_for_function("document.querySelector('#f-machine').value === 'm5' && document.querySelector('#f-op').value === 'get1'")
    if page.input_value("#f-edition") != "latest" or not page.text_content("#machine-note").startswith("Edition %s " % newest["m5"]):
        bad("%s: default m5 view is not the newest edition %s" % (tag, newest["m5"]))
    ids = page.evaluate("Array.from(document.querySelectorAll('#board-main .rid')).map(e => e.textContent)")
    want = sorted(r["id"] for r in D["rows"] if r["machine"] == "m5" and r["op"] == "get1" and r["edition"] == newest["m5"]
                  and r["median_ms"] is not None)
    if sorted(ids) != want:
        bad("%s: default m5/get1 rows are not edition %s" % (tag, newest["m5"]))
    notes = page.evaluate("Array.from(document.querySelectorAll('#board-main tr')).filter(tr => tr.querySelector('.tag-note')).map(tr => tr.querySelector('.rid').textContent)")
    if sorted(notes) != sorted(i for i in want if i.split(".")[0] in D.get("entrant_notes", {})):
        bad("%s: entrant-note tags on %s" % (tag, notes))
    page.evaluate("() => { window.__ev = [] }")
    page.select_option("#f-edition", "v0.3.1")
    page.wait_for_function("location.hash.indexOf('&ed=v0.3.1') > 0")
    if page.evaluate("window.__ev") != [["edition", "v0.3.1"]]:
        bad("%s: edition filter event %s" % (tag, page.evaluate("window.__ev")))
    if not page.text_content("#machine-note").startswith("Edition v0.3.1 "):
        bad("%s: v0.3.1 view note %r" % (tag, page.text_content("#machine-note")[:40]))
    opts = page.evaluate("Array.from(document.querySelectorAll('#f-machine option')).map(o => o.value)")
    if opts != ["m5", "air", "vps", "vps-strict"]:
        bad("%s: v0.3.1 machine options %s" % (tag, opts))
    page.select_option("#f-edition", "v0.4")
    page.wait_for_function("location.hash.indexOf('&ed=v0.4') > 0")
    opts = page.evaluate("Array.from(document.querySelectorAll('#f-machine option')).map(o => o.value)")
    if opts != [m["id"] for m in D["machines"] if m["edition"] == "v0.4"]:
        bad("%s: v0.4 machine options %s" % (tag, opts))
    page.select_option("#f-edition", "latest")
    page.wait_for_function("location.hash.indexOf('&ed=') < 0")


def anchors(browser, url, tag):
    """Section links survive the app: a deep link and a subnav click both keep #methodology and show the section."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    page.goto(url + "#methodology")
    page.wait_for_selector("html[data-ready]")
    page.wait_for_timeout(300)
    top = page.evaluate("document.querySelector('#methodology').getBoundingClientRect().top")
    if page.evaluate("location.hash") != "#methodology" or not (-5 <= top <= 120):
        bad("%s: #methodology deep link: hash %s, section top %.0f" % (tag, page.evaluate("location.hash"), top))
    page.evaluate("() => window.scrollTo(0, 0)")
    page.click(".subnav a[href='#entrants']")
    page.wait_for_timeout(500)
    top = page.evaluate("document.querySelector('#entrants').getBoundingClientRect().top")
    if page.evaluate("location.hash") != "#entrants" or not (-5 <= top <= 120):
        bad("%s: subnav #entrants: hash %s, section top %.0f" % (tag, page.evaluate("location.hash"), top))
    # A filter change after a section link takes the address bar back for the view.
    page.select_option("#f-op", "get5")
    page.wait_for_function("location.hash.indexOf('op=get5') > 0")
    ctx.close()


if __name__ == "__main__":
    main()
