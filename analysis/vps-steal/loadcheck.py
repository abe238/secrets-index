import glob, json, os, statistics as st, sys
S = sys.argv[1]
TH = 4.0
def med(v): return st.median(v) if v else None
print("== par20 sessions: probe readings at night on this host")
for d in sorted(glob.glob(S + "/session-*-par20")):
    m = json.load(open(d + "/session.json"))
    pr = [p["outside"] for k in ("fast", "slow") for p in m.get("outside_probes", {}).get(k, [])]
    lr = m["load_rule"]
    print(f"{m['session'][:30]} seed{m['seed']} outside probes min/med/max {min(pr):.2f}/{med(pr):.2f}/{max(pr):.2f} n={len(pr)}"
          f" judged over={lr['rounds_over']}/{lr['rounds']} load1 over (not judged)={lr.get('load1_rounds_over_not_judged')}")
print("\n== main sessions: per-case median, rounds with pre-round load > 4 vs <= 4 (timed, ok only)")
allr, sessmed = [], {}
for d in sorted(glob.glob(S + "/session-*-main")):
    m = json.load(open(d + "/session.json"))
    hi, lo, ev, od = {}, {}, {}, {}
    for line in open(d + "/attempts.jsonl"):
        a = json.loads(line)
        if not a["p"].endswith("timed") or not a["ok"]:
            continue
        ms = a["ns"] / 1e6
        (hi if a["load"] > TH else lo).setdefault(a["c"], []).append(ms)
        (ev if a["r"] % 2 == 0 else od).setdefault(a["c"], []).append(ms)
        sessmed.setdefault(m["seed"], {}).setdefault(a["c"], []).append(ms)
    rat = [med(hi[c]) / med(lo[c]) for c in hi if c in lo and len(hi[c]) >= 5 and len(lo[c]) >= 5]
    noise = [med(ev[c]) / med(od[c]) for c in ev if c in od]
    lr = m["load_rule"]
    nh = max((len(v) for v in hi.values()), default=0)
    s = (f"seed{m['seed']} discard={lr['discard']} over={lr['rounds_over']}/{lr['rounds']} hi-rounds/case<= {nh}")
    if rat:
        rat.sort(); noise.sort()
        s += (f" | hi/lo ratio median {med(rat):.3f} p10 {rat[len(rat)//10]:.3f} p90 {rat[9*len(rat)//10]:.3f} cases={len(rat)}"
              f" | even/odd noise median {med(noise):.3f} p10 {noise[len(noise)//10]:.3f} p90 {noise[9*len(noise)//10]:.3f}")
        allr += rat
    print(s)
print("\n== per-case median vs seeds 21+22 (kept) baseline: median ratio over cases")
base = {}
for sd in (21, 22):
    for c, v in sessmed.get(sd, {}).items():
        base.setdefault(c, []).append(med(v))
for sd in sorted(sessmed):
    r = sorted(med(v) / med(base[c]) for c, v in sessmed[sd].items() if c in base)
    print(f"seed{sd}: median {med(r):.3f} p10 {r[len(r)//10]:.3f} p90 {r[9*len(r)//10]:.3f}")
