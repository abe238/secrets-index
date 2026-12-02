#!/usr/bin/env python3
"""overlay_cases.py BASE.json OUT.json

Adds rows to a cases-mac.json made by the unchanged harness/gen_cases.py. Existing entrants and rows are copied
byte-for-byte (checked at the end); only NEW entrants and NEW rows are appended. Nothing in harness/ is edited.

Why (see RUNLOG.md, deviations 1 and 2):
  * The generator's secrets-fast and age Secure Enclave stores are written with `age -e -i se.key` under
    age-plugin-se 0.2.1, which writes a `piv-p256` stanza (formats/COMPAT.md row w07), while its fnox and sops
    Secure Enclave stores are written with `age -r age1tag1...`, which writes `p256tag` (row w01). Those rows do
    not share a recipient type. Group "se-p256tag" adds secrets-fast, age and rage rows on a `p256tag` store
    written by age 1.3.2 with -r, the same recipient type and writer as the generator's fnox and sops rows.
  * Group "se-tagv2": every tool that can read it, on stores written by age 1.4.0 with -r age1tag1
    (`p256tagv2`), read through age-plugin-se 0.3.0 staged in RUNROOT/tools/age140 (Homebrew 1.3.2 / 0.2.1 stay
    pinned and are never on these rows' PATH).
  * Group "soft-nodefault": the product's --no-default-features build (round2/bin/BUILD.md, the build meant for
    software-key mode) on the same software-key store as secrets-fast.soft.

Row argv shapes are cloned from the generator's own rows; only the store, key, PATH, artifact and id change.
"""
import copy, json, sys

BREW = "/opt/homebrew/bin"
A140 = "{tools}/age140"
UB = "/usr/bin:/bin"
SEGEN = ("mkdir -p {entrant}/keys && { [ -f {entrant}/keys/<K> ] || <PLUG> keygen --access-control none "
         "--recipient-type tag -o {entrant}/keys/<K> >/dev/null 2>&1; } && "
         "sepub=$(/usr/bin/sed -n 's/^# public key: //p' {entrant}/keys/<K> | /usr/bin/head -1) && [ -n \"$sepub\" ]")


def segen(plug, k="se.key"):
    return SEGEN.replace("<PLUG>", plug).replace("<K>", k)


def main():
    base_p, out_p = sys.argv[1], sys.argv[2]
    base = json.load(open(base_p))
    out = copy.deepcopy(base)
    rows = {c["id"]: c for c in base["cases"]}
    new_rows = []

    def clone(src_id, new_id, entrant, *, repl=(), env_path=None, note="", artifact=None, version=None, mode=None):
        c = copy.deepcopy(rows[src_id])
        js = json.dumps(c["argv"])
        for a, b in repl:
            js = js.replace(a, b)
        c["argv"] = json.loads(js)
        tool, config, op = new_id.split(".")[:3]
        c.update({"id": new_id, "entrant": entrant, "tool": tool, "config": config, "op": op,
                  "provenance": "new, unverified (overlay_cases.py)", "notes": c["notes"] + "; " + note})
        if env_path is not None:
            c["env"]["PATH"] = env_path
        if artifact:
            c["artifact"], c["artifact_sha256"] = artifact, None
        if version:
            c["version"] = version
        if mode:
            c["mode"] = mode
        assert new_id not in rows and new_id not in {r["id"] for r in new_rows}, new_id
        new_rows.append(c)

    SF_OPS = ["get1", "get5", "get1big", "miss", "run1", "run5", "run1-masked", "par20"]
    FN_OPS = ["get1", "get5", "dump", "get1big", "miss", "run1", "run5", "run1-masked", "par20"]
    SO_OPS = ["get1", "get1big", "dump", "run1", "miss"]

    # ---------------- secrets-fast: p256tag (age 1.3.2 -r) and p256tagv2 (age 1.4.0 -r) stores
    for ent, cfg, plug, age, path, how in (
            ("secrets-fast-p256tag", "se-p256tag", BREW + "/age-plugin-se", BREW + "/age", BREW + ":" + UB,
             "store written by age 1.3.2 with -r age1tag1 (stanza p256tag), key from age-plugin-se 0.2.1"),
            ("secrets-fast-tagv2", "se-tagv2", A140 + "/age-plugin-se", A140 + "/age", A140 + ":" + UB,
             "store written by age 1.4.0 with -r age1tag1 (stanza p256tagv2), key from age-plugin-se 0.3.0")):
        out["entrants"][ent] = {"tool": "secrets-fast", "author": True, "setup_status": "written", "daemons": [],
                                "setup": [{"argv": ["/bin/sh", "-c", segen(plug) + " && mkdir -p {entrant}/se/store && "
                                                    + age + " -r \"$sepub\" -o {entrant}/se/store/all.env.age"],
                                           "env": {"PATH": path}, "stdin": "fixture:main", "label": "se"}]}
        for op in SF_OPS:
            clone(f"secrets-fast.se-tag.{op}", f"secrets-fast.{cfg}.{op}", ent, note=how)

    # ---------------- secrets-fast --no-default-features build, software key (same store as secrets-fast.soft)
    for op in SF_OPS:
        clone(f"secrets-fast.soft.{op}", f"secrets-fast.soft-nodefault.{op}", "secrets-fast",
              repl=(("{tools}/secrets-fast/secrets-fast", "{tools}/secrets-fast-nd/secrets-fast"),),
              artifact="{tools}/secrets-fast-nd/secrets-fast",
              mode="non-default build: --no-default-features (frameworks loaded only for a chip key; round2/bin/BUILD.md)",
              note="the product's software-key-mode build, same store and key as secrets-fast.soft")

    # ---------------- age CLI: p256tag store read by 1.3.2 + 0.2.1; p256tagv2 store read by 1.4.0 + 0.3.0
    out["entrants"]["age-se"] = {"tool": "age", "author": False, "setup_status": "written", "daemons": [], "setup": [
        {"argv": ["/bin/sh", "-c", segen(BREW + "/age-plugin-se") + " && " + BREW + "/age -r \"$sepub\" -o {entrant}/se.env.age"],
         "env": {"PATH": BREW + ":" + UB}, "stdin": "fixture:main", "label": "se"},
        {"argv": ["/bin/sh", "-c", segen(A140 + "/age-plugin-se", "se2.key") + " && " + A140 + "/age -r \"$sepub\" -o {entrant}/se2.env.age"],
         "env": {"PATH": A140 + ":" + UB}, "stdin": "fixture:main", "label": "se"}]}
    clone("age.se-tag.dump", "age.se-p256tag.dump", "age-se",
          note="store written by age 1.3.2 -r age1tag1 (p256tag); read by age 1.3.2 + age-plugin-se 0.2.1")
    clone("age.se-tag.dump", "age.se-tagv2.dump", "age-se",
          repl=((BREW + "/age", A140 + "/age"), ("se.key", "se2.key"), ("se.env.age", "se2.env.age")),
          env_path=A140 + ":" + UB, artifact=A140 + "/age", version="1.4.0 (bench dir) + age-plugin-se 0.3.0 (bench dir)",
          note="store written by age 1.4.0 -r age1tag1 (p256tagv2); read by age 1.4.0 + age-plugin-se 0.3.0")

    # ---------------- rage (plugin client): both stanzas
    out["entrants"]["rage-se"] = {"tool": "rage", "author": False, "setup_status": "written", "daemons": [],
                                  "setup": copy.deepcopy(out["entrants"]["age-se"]["setup"])}
    for cfg, key, store, path, how in (("se-p256tag", "se.key", "se.env.age", BREW + ":" + UB, "p256tag via age-plugin-se 0.2.1"),
                                       ("se-tagv2", "se2.key", "se2.env.age", A140 + ":" + UB, "p256tagv2 via age-plugin-se 0.3.0")):
        clone("rage.soft.dump", f"rage.{cfg}.dump", "rage-se",
              repl=(("{entrant}/keys/soft.key", "{entrant}/keys/" + key), ("{entrant}/soft/all.env.age", "{entrant}/" + store)),
              env_path=path, note="Secure Enclave tag identity, " + how)
        new_rows[-1]["key_at_rest"] = "Secure Enclave no prompt"

    # ---------------- fnox and sops: p256tagv2 stores, read through age-plugin-se 0.3.0
    fse = [s for s in base["entrants"]["fnox"]["setup"] if s.get("label") == "se"]
    assert len(fse) == 1
    fs = copy.deepcopy(fse[0])
    fs["argv"][2] = fs["argv"][2].replace(BREW + "/age-plugin-se", A140 + "/age-plugin-se").replace(BREW + "/age -r", A140 + "/age -r")
    fs["env"]["PATH"] = A140 + ":" + UB
    assert BREW not in fs["argv"][2]
    out["entrants"]["fnox-tagv2"] = {"tool": "fnox", "author": False, "setup_status": "written", "daemons": [], "setup": [fs]}
    for op in FN_OPS:
        clone(f"fnox.se-tag.{op}", f"fnox.se-tagv2.{op}", "fnox-tagv2", env_path=A140 + ":" + UB,
              note="values written by age 1.4.0 -r age1tag1 (p256tagv2); fnox runs age-plugin-se 0.3.0 from PATH")

    sse = [s for s in base["entrants"]["sops"]["setup"] if s.get("label") == "se"]
    assert len(sse) == 2
    ss = []
    for s in sse:
        s = copy.deepcopy(s)
        # only the Secure Enclave key and the re-wrap to the tag recipient move to 1.4.0 / 0.3.0; the temporary
        # X25519 key stays age-keygen 1.3.2 (1.4.0 makes post-quantum keys by default, which sops cannot use)
        s["argv"][2] = s["argv"][2].replace(BREW + "/age-plugin-se", A140 + "/age-plugin-se").replace(BREW + "/age -a -r", A140 + "/age -a -r")
        assert A140 + "/age -a -r" in s["argv"][2]
        ss.append(s)
    out["entrants"]["sops-tagv2"] = {"tool": "sops", "author": False, "setup_status": "written", "daemons": [], "setup": ss}
    for op in SO_OPS:
        clone(f"sops.se-tag.{op}", f"sops.se-tagv2.{op}", "sops-tagv2", env_path=A140 + ":" + UB,
              note="data key re-wrapped by age 1.4.0 -r age1tag1 (p256tagv2); sops runs age-plugin-se 0.3.0 from PATH")

    out["cases"] = base["cases"] + new_rows
    out["overlay"] = {"script": "results/mac/scripts/overlay_cases.py", "added_rows": len(new_rows),
                      "added_entrants": sorted(set(out["entrants"]) - set(base["entrants"]))}
    # proof that nothing existing changed
    assert out["cases"][:len(base["cases"])] == base["cases"]
    for k, v in base["entrants"].items():
        assert out["entrants"][k] == v, k
    ids = [c["id"] for c in out["cases"]]
    assert len(ids) == len(set(ids))
    json.dump(out, open(out_p, "w"), indent=1)
    print(f"wrote {out_p}: {len(base['cases'])} base rows unchanged + {len(new_rows)} new rows; new entrants {out['overlay']['added_entrants']}")


if __name__ == "__main__":
    main()
