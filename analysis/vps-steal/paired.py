#!/usr/bin/env python3
# Per VPS main session: every secrets-fast.soft.<op> row against every rival row of the same op (same size or scope
# suffix), by per-session median of timed, contract-meeting attempts. Prints the losses and the closest margin.
# Usage: python3 -I paired.py <dir holding session-*-main dirs>   (output saved as paired.txt)
import glob, json, statistics as st, sys
for d in sorted(glob.glob(sys.argv[1] + "/session-*-main"), key=lambda x: int(x.split("seed")[1].split("-")[0])):
    m = json.load(open(d + "/session.json")); ops = {c: v["op"] for c, v in m["cases"].items()}
    t = {}
    for line in open(d + "/attempts.jsonl"):
        a = json.loads(line)
        if a["p"].endswith("timed") and a["ok"]:
            t.setdefault(a["c"], []).append(a["ns"] / 1e6)
    med = {c: st.median(v) for c, v in t.items()}
    losses, margins = [], []
    for ours in [c for c in med if c.startswith("secrets-fast.soft.")]:
        op = ops[ours]; suf = ours.split(".", 2)[2]
        for c in med:
            if c == ours or ops[c] != op or c.startswith("secrets-fast.") or c.startswith("floor"):
                continue
            if suf.count(".") and not c.endswith(suf.split(".", 1)[1]):  # s500/s5000/scope5 variants pair with same suffix
                continue
            if not suf.count(".") and c.count(".") > 2:
                continue
            r = med[c] / med[ours]; margins.append((r, ours, c))
            if r <= 1.0:
                losses.append(f"{c} {med[c]:.2f} vs {ours} {med[ours]:.2f}")
    margins.sort()
    print(f"seed{m['seed']}: pairs={len(margins)} losses={len(losses)} closest={margins[0][0]:.2f}x ({margins[0][2]} vs {margins[0][1]})"
          f" ours get1 {med.get('secrets-fast.soft.get1', 0):.2f} fnox.soft.get1 {med.get('fnox.soft.get1', 0):.2f}" + (" LOSSES: " + "; ".join(losses) if losses else ""))
