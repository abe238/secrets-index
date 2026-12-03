#!/usr/bin/env python3
"""Chart images for README.md, drawn only from the site data (never typed by hand).

Usage: python3 -I -B scripts/readme-charts.py [OUT_DIR]   (default: .github/assets/charts)
Reads site/data/index.json and the edition file it points to (site/data/editions/<edition>.json),
writes one light and one dark SVG per chart. Standard library only. Rerun it after
scripts/build-index-data.py whenever a new edition is published.

Selection rules (stated in each chart, so the picture never hides a row by hand):
- Only ranked rows with a median get a bar. Unranked rows with a median are left out. A row with
  no median (for example fastsecrets.pwkey.get1, which failed validation) is listed with the text
  "not measured" and no bar, never drawn as zero.
- "Fastest N": the N ranked rows with the lowest median in the stated field. Every other row is
  on the leaderboard at https://secrets-index.abediaz.ai.
- The bar is the median of session medians; the thin line runs to the pooled p90.
- Rows from the author's tools carry [author], as in every table in this repository.
"""
import json, os, sys, textwrap
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, ".github", "assets", "charts")
SITE = "https://secrets-index.abediaz.ai/"

ed = json.load(open(os.path.join(HERE, "site", "data", "index.json")))
_edfile = json.load(open(os.path.join(HERE, "site", "data", "editions", ed["edition"] + ".json")))
assert _edfile["rows"] == ed["rows"], "site/data/index.json and its edition file disagree; rebuild the site data"
ROWS = ed["rows"]
MACHINES = {m["id"]: m for m in ed["machines"]}

W = 880
PAD = 28
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
CW = 6.65  # approximate width of one 11 px monospace character, for layout only

THEMES = {
    "light": dict(bg="#fbfaf7", line="#e2ded5", text="#1c1b19", muted="#5f5b53", grid="#ece8df",
                  author="#1f5fbf", software="#8d96a3", chip="#7b68c4", keychain="#5c8f6b",
                  other="#b5aea2", cache="#c98a1b", whisker="#3d3a35"),
    "dark": dict(bg="#1b1d20", line="#2f3236", text="#e9e7e2", muted="#a5a199", grid="#26292d",
                 author="#7fb0ff", software="#6f7884", chip="#a594f0", keychain="#7fbf91",
                 other="#5b5852", cache="#e2a93b", whisker="#d8d4cb"),
}
MODE_LABEL = {m["id"]: m["label"] for m in ed["modes"]}


def ranked(machine, op, modes=None):
    out = [r for r in ROWS if r["machine"] == machine and r["op"] == op and r["ranked"]
           and r["median_ms"] is not None and (modes is None or r["mode"] in modes)]
    return sorted(out, key=lambda r: r["median_ms"])


def not_measured(machine, op):
    """Rows the edition lists for this op with no median (e.g. failed validation): drawn as text, never as a bar."""
    return [r for r in ROWS if r["machine"] == machine and r["op"] == op and r["median_ms"] is None]


def nm_reason(r):
    key = f'{r["key_at_rest"]} key, ' if r["mode"] == "other" else ""
    for why in r["not_ranked_because"]:
        if "failed validation" in why:
            return key + "not measured: " + why[why.index("failed validation"):]
    return key + "not measured"


def label(r):
    # the row id without its op suffix: fastsecrets.soft.get1 -> fastsecrets.soft
    return r["id"][: -(len(r["op"]) + 1)] if r["id"].endswith("." + r["op"]) else r["id"]


def color(r, t):
    if r["author"] and r["tool"] == ed["author_entrant"]:
        return t["author"]
    if r["bucket"] == "rival-chip-cache":
        return t["cache"]
    return t.get(r["mode"], t["other"])


def ticks(top, max_ticks=5):
    """A round tick step so the axis ends at or above top with at most max_ticks steps."""
    steps = sorted(st * mag for st in (1, 2, 2.5, 5) for mag in (0.1, 1, 10, 100, 1000, 10000))
    step = next(st for st in steps if top * 1.04 / st <= max_ticks)
    n = -(-top * 1.04 // step)
    return step, int(n)


def mname(m):
    h = m["heading"].split(":")[0]
    return h[len("macOS, "):] if h.startswith("macOS, ") else h


def short(m):
    """Machine name without core count, for titles: 'Apple M5 Pro', 'Linux VPS, AMD EPYC 9354P'."""
    return mname(m).split(" (")[0]


def waiver(m):
    # stated on every chart that draws the as-published Linux rows
    return ["Linux as published: the load rule was waived on this shared VPS (PROTOCOL.md v0.3.1)."] if m["id"] == "vps" else []


def fmt(v):
    return f"{v:.2f}"


def tick_label(v):
    return f"{v:g}"


class Svg:
    def __init__(self, t):
        self.t, self.parts = t, []

    def text(self, x, y, s, size=12, fill=None, weight=400, anchor="start", mono=False):
        fam = MONO if mono else SANS
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" '
                          f'font-weight="{weight}" fill="{fill or self.t["text"]}" text-anchor="{anchor}">{escape(s)}</text>')

    def rect(self, x, y, w, h, fill, rx=0, extra=""):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>')

    def line(self, x1, y1, x2, y2, stroke, width=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"{d}/>')

    def doc(self, h, title):
        t = self.t
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img">'
                f'<title>{escape(title)}</title>'
                f'<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                f'<rect width="6" height="6" fill="{t["cache"]}" opacity="0.45"/><rect width="3" height="6" fill="{t["cache"]}"/></pattern></defs>'
                f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>')
        return head + "".join(self.parts) + "</svg>\n"


ROW_H = 22
OPS = {o["id"]: o["description"] for o in ed["ops"]}


def label_width(rows, name_fn=None):
    name_fn = name_fn or label
    return max(len(name_fn(r)) * CW + (5 + 8 * 5.8 if r["author"] else 0) for r in rows) + 14


def panel(s, x, y, w, title, rows, groups=None, desc=None, name_fn=None, dim=None):
    """dim(r) -> True draws that bar lighter (used for the get1 half of a get1/par20 pair)."""
    name_fn = name_fn or label
    """Bars with a p90 whisker on one linear scale. Returns the y below the panel."""
    t = s.t
    s.text(x, y, title, size=13.5, weight=650, mono=desc is not None)
    if desc:
        for line in textwrap.wrap(desc, int(w / 6.9)):
            y += 16
            s.text(x, y, line, size=11.5, fill=t["muted"])
    y += 12
    vw = 52
    lw = label_width(rows, name_fn)
    bx0, bx1 = x + lw, x + w - vw
    top = max(r["p90_ms"] or r["median_ms"] for r in rows if r["median_ms"] is not None)
    step, n = ticks(top, 4 if (bx1 - bx0) < 200 else 5)
    amax = step * n
    scale = (bx1 - bx0) / amax
    items = []
    if groups:
        for name, rs in groups:
            if rs:
                items.append(("group", name))
                items += [("row", r) for r in rs]
    else:
        items = [("row", r) for r in rows]
    h = sum(18 if k == "group" else ROW_H for k, _ in items)
    for i in range(n + 1):
        gx = bx0 + (bx1 - bx0) * i / n
        s.line(gx, y + 2, gx, y + h + 4, t["grid"])
    cy = y + 2
    for kind, r in items:
        if kind == "group":
            s.text(x, cy + 13, r, size=11, fill=t["muted"], weight=600)
            cy += 18
            continue
        mid = cy + ROW_H / 2
        c = color(r, t)
        is_author = r["author"]
        ours = is_author and r["tool"] == ed["author_entrant"]
        name = name_fn(r)
        s.text(x, mid + 4, name, size=11, mono=True, weight=700 if is_author else 400,
               fill=t["author"] if ours else t["text"])
        if is_author:
            s.text(x + len(name) * CW + 5, mid + 3.5, "[author]", size=9.5, mono=True, fill=t["muted"])
        if r["median_ms"] is None:
            s.text(bx0, mid + 4, nm_reason(r), size=11, fill=t["muted"])
            cy += ROW_H
            continue
        mw = max(r["median_ms"] * scale, 2)
        fill = "url(#hatch)" if r["bucket"] == "rival-chip-cache" else c
        s.rect(bx0, mid - 5, mw, 10, fill, rx=2, extra='opacity="0.5"' if dim and dim(r) else "")
        if r["p90_ms"] and r["p90_ms"] > r["median_ms"]:
            px = bx0 + r["p90_ms"] * scale
            s.line(bx0 + mw, mid, px, mid, t["whisker"], 1)
            s.line(px, mid - 4, px, mid + 4, t["whisker"], 1)
        s.text(x + w, mid + 4, fmt(r["median_ms"]), size=11, mono=True, anchor="end",
               weight=700 if is_author else 400, fill=c if ours else t["text"])
        cy += ROW_H
    ay = y + h + 18
    for i in range(n + 1):
        gx = bx0 + (bx1 - bx0) * i / n
        last = i == n
        s.text(gx, ay, tick_label(step * i) + (" ms" if last else ""), size=10, fill=t["muted"],
               anchor="end" if last else "middle", mono=True)
    return ay + 10


def header(s, title, sub):
    s.text(PAD, 40, title, size=19, weight=700)
    y = 62
    # wrap for wide fallback fonts too (Verdana is about 7.2 px per character at 12.5 px)
    for line in [w for para in sub for w in textwrap.wrap(para, int((W - 2 * PAD) / 7.4))]:
        s.text(PAD, y, line, size=12.5, fill=s.t["muted"])
        y += 18
    return y + 14


def legend(s, y, keys):
    t = s.t
    x = PAD
    for key, name in keys:
        fill = "url(#hatch)" if key == "cache" else t[key]
        s.rect(x, y - 9, 14, 10, fill, rx=2)
        s.text(x + 20, y, name, size=11.5, fill=t["muted"])
        x += 20 + len(name) * 6.4 + 22
    s.line(x, y - 4, x + 18, y - 4, t["whisker"])
    s.line(x + 18, y - 8, x + 18, y, t["whisker"])
    s.text(x + 24, y, "p90", size=11.5, fill=t["muted"])
    return y + 14


def footer(s, y, text):
    s.text(PAD, y + 8, text, size=11, fill=s.t["muted"])
    return y + 26


def src_line(machines):
    return (f"secrets-index {ed['edition']} ({ed['data_date']}). Median of session medians; p90 pooled. "
            f"Interactive: {SITE.replace('https://', '').rstrip('/')}")


# ---------- charts ----------

NM_NOTE = "A row that was not measured is labeled \"not measured\", never drawn as zero."


def chart_ops(theme, machine, ops, what, n=5):
    s = Svg(THEMES[theme])
    m = MACHINES[machine]
    y = header(s, f"{what}: {short(m)}",
               [f"Software key. Per operation, the {n} fastest ranked rows among tools with a plain key file on disk. Each panel has its own scale.",
                "Milliseconds; shorter is faster.", NM_NOTE] + waiver(m))
    for op in ops:
        rows = ranked(machine, op, {"software"})[:n] + not_measured(machine, op)
        if rows:
            y = panel(s, PAD, y + 4, W - 2 * PAD, op, rows, desc=OPS[op]) + 16
    y = legend(s, y + 4, [("author", "fastsecrets [author]"), ("software", "other tools, software key")])
    y = footer(s, y, src_line([machine]))
    return s.doc(y, f"secrets-index: {what.lower()}, software key, {m['label']}")


def chart_modes(theme, machine="m5", ops=("get1", "par20")):
    s = Svg(THEMES[theme])
    m = MACHINES[machine]
    y = header(s, f"Key modes side by side: {mname(m)}",
               ["Software key: the 4 fastest ranked rows. Secure Enclave chip key and OS keychain: every ranked row.",
                "Milliseconds; shorter is faster. Each panel has its own scale.", NM_NOTE])
    for op in ops:
        groups = [
            ("Software key (key file on disk)", ranked(machine, op, {"software"})[:4]),
            ("Secure Enclave chip key", ranked(machine, op, {"chip"})),
            ("OS keychain (reference rows, outside the headline claim)", ranked(machine, op, {"keychain"})),
            ("Not measured", not_measured(machine, op)),
        ]
        rows = [r for _, g in groups for r in g]
        y = panel(s, PAD, y + 4, W - 2 * PAD, op, rows, groups=groups, desc=OPS[op]) + 16
    y = legend(s, y + 4, [("author", "fastsecrets [author]"), ("software", "software key"), ("chip", "chip key"),
                          ("cache", "chip key + plaintext cache"), ("keychain", "keychain")])
    y = footer(s, y, src_line([machine]))
    return s.doc(y, f"secrets-index: key modes side by side, {m['label']}")


def chart_machines(theme, op="get1", machines=("m5", "air", "vps"), n=6):
    s = Svg(THEMES[theme])
    y = header(s, f"Read one secret ({op}) with a software key, on three machines",
               [f"The {n} fastest ranked rows per machine. Each machine has its own scale: the benchmark never compares machines.",
                "Milliseconds; shorter is faster.", NM_NOTE] + waiver(MACHINES["vps"]))
    for mid in machines:
        m = MACHINES[mid]
        rows = ranked(mid, op, {"software"})[:n] + not_measured(mid, op)
        y = panel(s, PAD, y + 4, W - 2 * PAD, mname(m), rows) + 16
    y = legend(s, y + 4, [("author", "fastsecrets [author]"), ("software", "other tools, software key")])
    y = footer(s, y, src_line(machines))
    return s.doc(y, f"secrets-index: {op} on three machines")


def chart_parallel(theme, machine="m5", single="get1", par="par20"):
    """Every row ranked in par20, beside the same tool and config's get1 row (if ranked)."""
    s = Svg(THEMES[theme])
    m = MACHINES[machine]
    y = header(s, f"One read ({single}) vs 20 reads at once ({par}): {mname(m)}",
               [f"Every ranked {par} row, sorted by {par} median, with the same tool and config's {single} row above it (lighter bar).",
                f"{par}: wall time until all 20 concurrent reads exit. Milliseconds; shorter is faster. One scale for the whole chart."])
    groups = []
    for r in ranked(machine, par):
        base = r["id"][: -len(par)] + single
        g = [x for x in ROWS if x["machine"] == machine and x["id"] == base and x["ranked"] and x["median_ms"] is not None]
        tag = {"software": "software key", "chip": "chip key", "keychain": "OS keychain"}.get(r["mode"], r["mode"])
        if r["bucket"] == "rival-chip-cache":
            tag += ", plaintext cache"
        groups.append((f"{label(r)} ({tag})", g + [r]))
    rows = [x for _, g in groups for x in g]
    y = panel(s, PAD, y + 4, W - 2 * PAD, f"{single} and {par}", rows, groups=groups,
              name_fn=lambda r: r["op"], dim=lambda r: r["op"] == single) + 16
    y = legend(s, y + 4, [("author", "fastsecrets [author]"), ("software", "software key"), ("chip", "chip key"),
                          ("cache", "chip key + plaintext cache"), ("keychain", "keychain")])
    y = footer(s, y, src_line([machine]))
    return s.doc(y, f"secrets-index: {single} vs {par}, {m['label']}")


def chart_scale(theme, machines=("m5", "air", "vps"), ops=("get1", "get1.s500", "get1.s5000", "get1.scope5")):
    """Store size: only tools that ran the scale variants (their rows exist for every op listed)."""
    s = Svg(THEMES[theme])
    y = header(s, "Store size: one read from 51, 500 and 5000 values, and from a 5-scope store",
               ["Every ranked row of the scale variants, grouped by op. Each machine has its own scale.",
                "Milliseconds; shorter is faster. get1 reads from the standard 51-value store."] + waiver(MACHINES["vps"]))
    for mid in machines:
        tools = {r["tool"] + "." + r["config"] for r in ranked(mid, ops[1])}
        groups = [(f"{op}: {OPS[op].rstrip('.')}", [r for r in ranked(mid, op) if r["tool"] + "." + r["config"] in tools])
                  for op in ops]
        rows = [r for _, g in groups for r in g]
        y = panel(s, PAD, y + 4, W - 2 * PAD, mname(MACHINES[mid]), rows, groups=groups) + 16
    y = legend(s, y + 4, [("author", "fastsecrets [author]"), ("software", "other tools, software key")])
    y = footer(s, y, src_line(machines))
    return s.doc(y, "secrets-index: store size")


def banner(theme):
    t = THEMES[theme]
    s = Svg(t)
    h = 230
    tools = sorted({r["tool"] for r in ROWS if r["bucket"] != "floor"})
    ops = [o for o in ed["ops"] if o["id"] != "floor"]
    nmach = len([m for m in ed["machines"] if not m["id"].endswith("-strict")])
    ix, iy, sz = W / 2 - 24, 30, 48
    s.rect(ix, iy, sz, sz, t["author"], rx=10.5)
    ink = t["bg"]
    for bx, by, bh in ((7, 18, 7), (14, 12, 13), (21, 7, 18)):
        s.rect(ix + bx * 1.5, iy + by * 1.5, 6, bh * 1.5, ink)
    s.text(W / 2, 124, "secrets-index", size=38, weight=750, anchor="middle")
    s.text(W / 2, 158, "How fast can an agent read a secret?", size=19, weight=500, anchor="middle", fill=t["muted"])
    s.text(W / 2, 192, f"{len(tools)} tools \u00b7 {len(ops)} operations \u00b7 {nmach} machines \u00b7 edition {ed['edition']} \u00b7 every attempt published",
           size=12.5, anchor="middle", mono=True, fill=t["muted"])
    return s.doc(h, "secrets-index: how fast can an agent read a secret?")


def main():
    os.makedirs(OUT, exist_ok=True)
    charts = {
        "banner": banner,
        "reads-m5": lambda t: chart_ops(t, "m5", ("get1", "get5", "get1big", "miss"), "Reading secrets"),
        "runs-m5": lambda t: chart_ops(t, "m5", ("run1", "run5", "par20", "cold"), "Starting programs, parallel and cold reads"),
        "key-modes-m5": chart_modes,
        "machines-get1": chart_machines,
        "parallel-m5": chart_parallel,
        "store-size": chart_scale,
        "reads-air": lambda t: chart_ops(t, "air", ("get1", "get5", "get1big", "miss"), "Reading secrets"),
        "runs-air": lambda t: chart_ops(t, "air", ("run1", "run5", "par20", "cold"), "Starting programs, parallel and cold reads"),
        "reads-vps": lambda t: chart_ops(t, "vps", ("get1", "get5", "get1big", "miss"), "Reading secrets"),
        "runs-vps": lambda t: chart_ops(t, "vps", ("run1", "run5", "par20", "cold"), "Starting programs, parallel and cold reads"),
    }
    for name, fn in charts.items():
        for theme in THEMES:
            p = os.path.join(OUT, f"{name}-{theme}.svg")
            with open(p, "w") as f:
                f.write(fn(theme))
            print(p)


if __name__ == "__main__":
    main()
