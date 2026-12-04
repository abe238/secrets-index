#!/usr/bin/env python3
"""fetch_edition.py DL RUNROOT [--lock editions/v0.4/tools.lock.json]

Downloads every artifact of the v0.4 edition lock into DL, checks the archive against the recorded sha256 (and against
the publisher's SHA256SUMS line when the lock names one), unpacks it into its own empty directory, then copies each
"stage" file into RUNROOT/tools/<path> and checks the copied file's sha256. Exits non-zero, with one line per problem,
if anything differs. Nothing downloaded is executed. Standard library plus /usr/bin/tar and /usr/bin/unzip.
"""
import hashlib, json, os, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "secrets-index-rerun"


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


def main():
    a = sys.argv[1:]
    lock_p = os.path.join(HERE, "tools.lock.json")
    if "--lock" in a:
        i = a.index("--lock")
        lock_p = a[i + 1]
        del a[i:i + 2]
    if len(a) != 2:
        sys.exit(__doc__)
    dl, root = (os.path.abspath(x) for x in a)
    tools = os.path.join(root, "tools")
    if not os.path.isdir(tools):
        sys.exit(f"no {tools}: run coord.py init first")
    lock = json.load(open(lock_p))
    bad = []
    for art in lock["artifacts"]:
        d = os.path.join(dl, art["file"] + ".d")
        os.makedirs(d, exist_ok=True)
        arc = os.path.join(d, art["file"])
        try:
            get(art["url"], arc)
        except Exception as e:  # noqa: BLE001 (report every failure)
            bad.append(f"{art['name']}: download failed: {e}")
            continue
        got = sha(arc)
        if got != art["sha256"]:
            bad.append(f"{art['name']}: archive sha256 {got} differs from the lock {art['sha256']}")
            continue
        if art.get("checksum_file"):
            sums = os.path.join(d, "SHA256SUMS")
            try:
                get(art["checksum_file"], sums)
                lines = {l.split()[1].lstrip("*"): l.split()[0] for l in open(sums) if len(l.split()) == 2}
                if lines.get(art["file"]) != got:
                    bad.append(f"{art['name']}: publisher's SHA256SUMS says {lines.get(art['file'])}, archive is {got}")
                    continue
            except Exception as e:  # noqa: BLE001
                bad.append(f"{art['name']}: checksum file: {e}")
                continue
        x = os.path.join(d, "x")
        shutil.rmtree(x, ignore_errors=True)
        os.makedirs(x)
        if arc.endswith(".zip"):
            subprocess.run(["/usr/bin/unzip", "-qo", arc, "-d", x], check=True)
        else:
            subprocess.run(["/usr/bin/tar", "-xzf", arc, "-C", x], check=True)
        subprocess.run(["/usr/bin/xattr", "-dr", "com.apple.quarantine", x], stderr=subprocess.DEVNULL)
        for dst, s in art["stage"].items():
            src = os.path.join(x, s["from"])
            out = os.path.join(tools, dst)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(src, out)
            os.chmod(out, 0o755)
            g = sha(out)
            if g != s["sha256"]:
                bad.append(f"{art['name']}: staged {dst} sha256 {g} differs from the lock {s['sha256']}")
            else:
                print(f"staged {dst} {art['version']} sha256 {g[:16]}... MATCH")
    if bad:
        print("FAILED:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print("OK: every edition artifact matches the lock")


if __name__ == "__main__":
    main()
