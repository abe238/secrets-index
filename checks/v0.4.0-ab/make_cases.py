import json, copy, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
keep = ["fastsecrets.soft.get1", "fastsecrets.se-p256tag.get1", "fastsecrets.se-p256tag.get5"]
base = [c for c in d["cases"] if c["id"] in keep]
assert len(base) == 3
cases = []
for c in base:
    c = copy.deepcopy(c); c["provenance"] = "published row, unchanged (0.3.1 control)"; cases.append(c)
    n = copy.deepcopy(c)
    n["id"] = c["id"].replace("fastsecrets.", "fastsecrets040.", 1)
    n["argv"] = ["{tools}/fs040/fastsecrets"] + c["argv"][1:]
    n["artifact"] = "{tools}/fs040/fastsecrets"
    n["provenance"] = "clone of published row, 0.4.0 binary, same entrant/store/key"
    cases.append(n)
ents = {
  "fastsecrets": copy.deepcopy(d["entrants"]["fastsecrets"]),
  "fastsecrets-p256tag": copy.deepcopy(d["entrants"]["fastsecrets-p256tag"]),
}
ents["fastsecrets"]["setup"] = ents["fastsecrets"]["setup"][:1]  # soft key + main store only
spec = {k: d[k] for k in ("schema", "protocol", "machine", "generator")}
spec["note"] = "v0.4.0 A/B: published fastsecrets get1/get5 rows (0.3.1) plus clones running the 0.4.0 binary"
spec["entrants"] = ents; spec["cases"] = cases
json.dump(spec, open(out, "w"), indent=1)
print([c["id"] for c in cases]); print(json.dumps(ents["fastsecrets"]["setup"], indent=1))
