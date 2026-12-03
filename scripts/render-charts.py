#!/usr/bin/env python3
"""Render the leaderboard's charts to static PNGs (light and dark, 2x) for READMEs.

Usage (any Python that has Playwright installed):
    python3 scripts/render-charts.py [--out site/assets/charts] [--browser chrome|chromium]

It builds the site with scripts/build-site.sh into a temp dir, serves it on 127.0.0.1, opens each chart in
export mode (index.html?export=1#machine=...&op=...) at 880 px wide, the width GitHub shows README images at,
and screenshots the chart's <figure>. Every image carries its own title, machine, operation, edition, data date,
units and scale, because a README reader sees no filters. Numbers come from site/data/index.json, as on the site.
"""
import argparse
import functools
import http.server
import os
import subprocess
import sys
import tempfile
import threading

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (file stem, figure id, machine, operation). Edit this list to add charts; the README links to these names.
CHARTS = [
    ("median-get1-m5", "fig-bars", "m5", "get1"),
    ("median-get1-air", "fig-bars", "air", "get1"),
    ("median-get1-linux", "fig-bars", "vps", "get1"),
    ("median-run1-m5", "fig-bars", "m5", "run1"),
    ("steadiness-get1-m5", "fig-tails", "m5", "get1"),
    ("keymodes-get1-m5", "fig-modes", "m5", "get1"),
    ("machines-get5", "fig-machines", "m5", "get5"),
    ("par20-vs-get1-m5", "fig-par", "m5", "get1"),
    ("par20-vs-get1-air", "fig-par", "air", "get1"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(REPO, "site", "assets", "charts"))
    ap.add_argument("--browser", default="chrome", choices=["chrome", "chromium"],
                    help="chrome uses the installed Google Chrome; chromium uses Playwright's bundled build")
    args = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is not installed for this Python: pip install playwright && playwright install chromium")

    os.makedirs(args.out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        site = os.path.join(tmp, "site")
        subprocess.run(["bash", os.path.join(REPO, "scripts", "build-site.sh"), site], check=True)
        handler = functools.partial(QuietHandler, directory=site)
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d/index.html?export=1" % srv.server_address[1]
        written = []
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="chrome") if args.browser == "chrome" else p.chromium.launch()
                for scheme in ("light", "dark"):
                    ctx = browser.new_context(viewport={"width": 880, "height": 1000}, device_scale_factor=2,
                                              color_scheme=scheme, reduced_motion="reduce")
                    errors = []
                    for stem, fig, machine, op in CHARTS:
                        page = ctx.new_page()  # a fresh page per chart: a hash-only change would not reload
                        page.on("pageerror", lambda e: errors.append(str(e)))
                        page.on("console", lambda m: errors.append("%s %s" % (m.text, m.location.get("url", ""))) if m.type == "error" else None)
                        page.on("requestfailed", lambda r: errors.append("%s %s" % (r.url, r.failure)))
                        page.goto("%s#machine=%s&op=%s&mode=all" % (base, machine, op), wait_until="networkidle")
                        page.wait_for_selector("html[data-ready]", timeout=15000)
                        page.evaluate("document.fonts.ready")
                        state = page.evaluate("[document.querySelector('#f-machine').value, document.querySelector('#f-op').value]")
                        if state != [machine, op]:
                            sys.exit("%s: page shows %s, expected %s/%s" % (stem, state, machine, op))
                        path = os.path.join(args.out, "%s-%s.png" % (stem, scheme))
                        page.locator("#" + fig).screenshot(path=path, animations="disabled")
                        written.append(path)
                        page.close()
                    # The favicon is fetched by the browser on its own schedule and is not part of any chart; Chrome
                    # sometimes drops that request against Python's test server. Anything else fails the run.
                    real = [e for e in errors if "icon.svg" not in e]
                    if len(real) != len(errors):
                        print("note: ignored %d favicon request failure(s)" % (len(errors) - len(real)))
                    if real:
                        sys.exit("browser errors: %s" % real)
                    ctx.close()
                browser.close()
        finally:
            srv.shutdown()
    for w in written:
        print("wrote", os.path.relpath(w, REPO), os.path.getsize(w), "bytes")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if __name__ == "__main__":
    main()
