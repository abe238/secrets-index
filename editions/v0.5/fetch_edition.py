#!/usr/bin/env python3
"""fetch_edition.py DL RUNROOT [ENTRANT.json ...]   (secrets-index edition v0.5)

Stages every artifact of editions/v0.5/tools.lock.json, then the darwin-arm64 artifacts of each entrant file given
(kit/entrants/<tool>.json). For each one: download into its own directory under DL (named by name, version and file,
so a new version never reuses an old download), check the archive's sha256, check it against the publisher's checksum
file when one is named, unpack into an empty directory, copy each "stage" entry into RUNROOT/tools/<path> and check
the staged file's sha256. A "tree" stage copies a whole folder (ditto) and pins its "main" file. Kinds: tar.gz, tar.xz,
tar, zip, raw. Same checks as editions/v0.4/fetch_edition.py and kit/sik stage_artifacts; nothing downloaded is run.
Exit 1, with one line per problem, if anything differs.
"""
import hashlib, json, os, re, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "secrets-index-rerun"
KINDS = ("tar.gz", "tar.xz", "tar", "zip", "raw")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def get(url, dest):
    if os.path.exists(dest):
        return
    tmp = dest + ".part"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=600) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    os.replace(tmp, dest)


def publisher_sum(path, name):
    """The hash a checksum file gives for `name`: 'HASH  name' lines (SHA256SUMS, checksums.txt), or a file holding
    only one hash (name.sha256)."""
    lines = [l.split() for l in open(path) if l.strip()]
    two = {p[1].lstrip("*"): p[0].lower() for p in lines if len(p) == 2}
    if two:
        return two.get(name)
    if len(lines) == 1 and len(lines[0]) == 1 and re.fullmatch(r"[0-9a-fA-F]{64}", lines[0][0]):
        return lines[0][0].lower()
    return None


def stage(arts, dl, tools):
    bad, ok = [], []
    for a in arts:
        kind = a.get("kind") or ("zip" if a["file"].endswith(".zip") else "tar.gz")
        if not a.get("sha256"):
            bad.append(f"{a['name']}: no sha256 pin; refusing to download")
            continue
        if kind not in KINDS:
            bad.append(f"{a['name']}: kind {kind!r} is not supported by the edition")
            continue
        d = os.path.join(dl, re.sub(r"[^A-Za-z0-9._-]", "_", f"{a['name'].split()[0]}-{a['version']}-{a['file']}") + ".d")
        os.makedirs(d, exist_ok=True)
        arc = os.path.join(d, a["file"])
        try:
            get(a["url"], arc)
        except Exception as e:  # noqa: BLE001 (report every failure)
            bad.append(f"{a['name']}: download failed: {e}")
            continue
        got = sha(arc)
        if got != a["sha256"]:
            bad.append(f"{a['name']}: archive sha256 {got} differs from the pin {a['sha256']}")
            continue
        if a.get("checksum_file"):
            sums = os.path.join(d, "PUBLISHER-SUMS")
            try:
                get(a["checksum_file"], sums)
                want = publisher_sum(sums, a["file"])
            except Exception as e:  # noqa: BLE001
                bad.append(f"{a['name']}: checksum file: {e}")
                continue
            if want != got:
                bad.append(f"{a['name']}: publisher's checksum file says {want}, archive is {got}")
                continue
        x = os.path.join(d, "x")
        shutil.rmtree(x, ignore_errors=True)
        os.makedirs(x)
        if kind == "zip":
            subprocess.run(["/usr/bin/unzip", "-qo", arc, "-d", x], check=True)
        elif kind == "raw":
            shutil.copyfile(arc, os.path.join(x, a["file"]))
        else:
            subprocess.run(["/usr/bin/tar", "-xf", arc, "-C", x], check=True)
        subprocess.run(["/usr/bin/xattr", "-dr", "com.apple.quarantine", x], stderr=subprocess.DEVNULL)
        for dst, s in a["stage"].items():
            out = os.path.join(tools, dst)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            src = os.path.join(x, s["from"])
            if s.get("tree"):
                if not os.path.isdir(src):
                    bad.append(f"{a['name']}: folder {s['from']} not in the archive")
                    continue
                shutil.rmtree(out, ignore_errors=True)
                subprocess.run(["/usr/bin/ditto", src, out], check=True)
                hashed = os.path.join(out, s["main"])
            else:
                try:
                    shutil.copyfile(src, out)
                except OSError as e:
                    bad.append(f"{a['name']}: {s['from']} not in the archive ({e.strerror})")
                    continue
                os.chmod(out, 0o755)
                hashed = out
            g = sha(hashed) if os.path.isfile(hashed) else "MISSING"
            if not s.get("sha256") or g != s["sha256"]:
                bad.append(f"{a['name']}: staged {dst} sha256 {g} differs from the pin {s.get('sha256')}")
            else:
                ok.append(f"staged {dst} {a['version']} sha256 {g[:16]}... MATCH")
    return bad, ok


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    dl, root = (os.path.abspath(x) for x in sys.argv[1:3])
    tools = os.path.join(root, "tools")
    if not os.path.isdir(tools):
        sys.exit(f"no {tools}: run coord.py init first")
    arts = list(json.load(open(os.path.join(HERE, "tools.lock.json")))["artifacts"])
    for p in sys.argv[3:]:
        e = json.load(open(p))
        arts += e["artifacts"]["darwin-arm64"]
    os.makedirs(dl, exist_ok=True)
    bad, ok = stage(arts, dl, tools)
    print("\n".join(ok))
    if bad:
        print("FAILED:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print(f"OK: all {len(arts)} edition artifacts match their pins")


if __name__ == "__main__":
    main()
