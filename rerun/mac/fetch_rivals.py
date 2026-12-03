#!/usr/bin/env python3
"""Download the macOS rival releases recorded in tools.lock.json, check each sha256 against the recorded one,
and unpack them in the layout harness/stage_rivals.sh expects as its SRC directory:

  SRC/tools/<name>/...      unpacked releases (same rules as the round-1 extract step)
  SRC/npm/node_modules      psst-cli, @dotenvx/dotenvx, varlock from the recorded npm tarballs (needs npm)
  SRC/ours                  the author's bash tool (bin/, VERSION) from the product repo, if --product-git is given

Usage: python3 rerun/mac/fetch_rivals.py SRC [--only NAME,NAME] [--product-git URL --product-ref REF] [--no-npm]
Exits non-zero if any download fails or any sha256 differs from the record. Nothing downloaded is executed.
Standard library only, plus /usr/bin/tar, /usr/bin/unzip, git (for --product-git) and npm (for the npm step).
Homebrew tools used in place (age 1.3.2, age-plugin-se 0.2.1, gnupg, node, python3) are only checked, not installed.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "secrets-index-rerun"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dest):
    headers = {"User-Agent": UA}
    if url.startswith("https://ghcr.io/v2/homebrew/"):
        headers["Authorization"] = "Bearer QQ=="  # Homebrew's documented anonymous token for bottle blobs
    req = urllib.request.Request(url, headers=headers)
    tmp = dest + ".part"
    with urllib.request.urlopen(req, timeout=600) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    os.replace(tmp, dest)


def extract(name, archive, tools):
    d = os.path.join(tools, name)
    os.makedirs(d, exist_ok=True)
    if archive.endswith((".tar.gz", ".tgz")):
        subprocess.run(["/usr/bin/tar", "-xzf", archive, "-C", d], check=True)
    elif archive.endswith(".tar.xz"):
        subprocess.run(["/usr/bin/tar", "-xJf", archive, "-C", d], check=True)
    elif archive.endswith(".zip"):
        subprocess.run(["/usr/bin/unzip", "-qo", archive, "-d", d], check=True)
    else:  # a bare binary (sops)
        shutil.copyfile(archive, os.path.join(d, name))
        os.chmod(os.path.join(d, name), 0o700)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--lock", default=os.path.join(HERE, "tools.lock.json"))
    ap.add_argument("--only", default="")
    ap.add_argument("--product-git")
    ap.add_argument("--product-ref", default="HEAD")
    ap.add_argument("--no-npm", action="store_true")
    a = ap.parse_args()
    lock = json.load(open(a.lock))
    only = {x for x in a.only.split(",") if x}
    src = os.path.abspath(a.src)
    dl, tools = os.path.join(src, "dl"), os.path.join(src, "tools")
    os.makedirs(dl, exist_ok=True)
    bad, npm_tgz = [], []
    for art in lock["artifacts"]:
        name, url = art["name"], art.get("url", "")
        if not url.startswith("https://"):
            # system / local items: check the recorded file when it is a path on this Mac
            f = art.get("file", "")
            if f.startswith("/opt/homebrew/") and (not only or name in only):
                got = sha(f) if os.path.exists(f) else None
                state = "MATCH" if got == art["sha256"] else ("MISSING" if got is None else "DIFFERS (version or build differs from the recorded run)")
                print(f"in place  {name}: {f} {state}")
            continue
        key = name.split(" ")[0].replace("npm:", "npm-").replace("/", "_")
        if only and name not in only and key not in only:
            continue
        d = os.path.join(dl, key)
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, art["file"])
        try:
            if not os.path.exists(dest):
                download(url, dest)
        except Exception as e:  # noqa: BLE001 (report every failure, keep going, exit non-zero at the end)
            bad.append(f"{name}: download failed: {e}")
            continue
        got = sha(dest)
        if got != art["sha256"]:
            bad.append(f"{name}: sha256 {got} differs from recorded {art['sha256']}")
            os.replace(dest, dest + ".REJECTED")
            continue
        print(f"verified  {name} {art['version']}: {art['file']} ({art['checksum'][:60]})")
        if name.startswith("npm:"):
            npm_tgz.append(dest)
        elif name == "mise":
            continue  # recorded for round 1 only; no v0.3 row uses it
        else:
            extract("gnu-getopt" if name.startswith("gnu-getopt") else key, dest, tools)
    if npm_tgz and not a.no_npm:
        npm = shutil.which("npm")
        if not npm:
            bad.append("npm not found: SRC/npm/node_modules not built (psst and dotenvx-npm rows need it)")
        else:
            nd = os.path.join(src, "npm")
            os.makedirs(nd, exist_ok=True)
            # The tarballs are sha256-checked above; their dependencies are resolved by npm now and are NOT pinned
            # by the record (GAPS.md).
            r = subprocess.run([npm, "install", "--no-audit", "--no-fund", "--ignore-scripts", "--prefix", nd] + npm_tgz)
            if r.returncode:
                bad.append(f"npm install failed ({r.returncode})")
    if a.product_git:
        od = os.path.join(src, "ours")
        os.makedirs(od, exist_ok=True)
        tmp = os.path.join(src, "product-repo")
        if not os.path.exists(tmp):
            subprocess.run(["git", "clone", "--quiet", "--no-checkout", a.product_git, tmp], check=True)
        arc = subprocess.run(["git", "-C", tmp, "archive", a.product_ref, "bin", "VERSION"], check=True, stdout=subprocess.PIPE).stdout
        subprocess.run(["/usr/bin/tar", "-x", "-C", od], input=arc, check=True)
        commit = subprocess.run(["git", "-C", tmp, "rev-parse", a.product_ref + "^{commit}"], check=True,
                                stdout=subprocess.PIPE, text=True).stdout.strip()
        open(os.path.join(od, "GIT_COMMIT"), "w").write(commit + "\n")
        print(f"product   bash tool from {commit}")
    else:
        print("product   skipped (no --product-git): the secrets-bash rows need SRC/ours, see RERUN.md")
    subprocess.run(["/usr/bin/xattr", "-dr", "com.apple.quarantine", tools], stderr=subprocess.DEVNULL)
    if bad:
        print("\nFAILED:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print(f"\nOK: SRC is {src}; next: sh harness/stage_rivals.sh RUNROOT {src}")


if __name__ == "__main__":
    main()
