python3 -I - <<'PY'
import hashlib, json, os, subprocess
arts = [json.loads(l) for l in open("/opt/fasb/lock.jsonl") if l.strip()]
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def dpkg(n):
    return subprocess.run(["dpkg-query", "-W", "-f", "${Version}", n], capture_output=True, text=True).stdout
lock = {
 "note": "Every artifact downloaded at image build time. 'checksum' says whether the sha256 was matched against a checksum file published by the project.",
 "base_images": [
  {"image": "ubuntu:24.04", "digest": "sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b"},
  {"image": "vaultwarden/server:1.37.5-alpine", "digest": "sha256:bbe684a02d6b0db54256ff88eac9754f4519284a7b26314afc241fd7d0918191",
   "use": "only /vaultwarden (static binary) is copied; Vaultwarden publishes no release binaries", "binary_sha256": sha("/opt/tools/bin/vaultwarden")}],
 "ours": [
  {"tool": "secrets-fast", "version": "0.1.0", "source": "round 1: the author's musl build; secretsindex rerun: not installed (round-2 rows use /opt/sf/secrets-fast)", "sha256": sha("/opt/ours/secrets-fast") if os.path.exists("/opt/ours/secrets-fast") else None},
  {"tool": "secrets (bash CLI)", "version": open("/opt/ours/VERSION").read().strip(), "source": "git archive bin VERSION of the product repo (secretsindex: rerun/linux/fetch_product.sh)", "git_commit": open("/opt/ours/GIT_COMMIT").read().strip() if os.path.exists("/opt/ours/GIT_COMMIT") else "b2d458019b4f6da57371651e226605b8ee7d6d77 (round 1)"}],
 "artifacts": arts,
 "npm": [{"tool": "psst-cli", "version": "0.7.1", "installed_with": "bun install -g --ignore-scripts psst-cli@0.7.1 (dependencies resolved by bun at build time; the registry tarball sha256 is in artifacts)"}],
 "distro_packages": {n: dpkg(n) for n in ("pass", "gnupg", "curl", "jq", "python3", "bash", "perl", "keepassxc", "strace", "openssl")},
 "distro_note": "pass, gnupg, curl, jq, perl and bash are Ubuntu 24.04 builds. The apt keepassxc 2.7.6 is installed but NOT benchmarked; keepassxc-cli rows use the official 2.8.0 AppImage.",
 "built_binaries_sha256": {n: sha("/opt/tools/bin/" + n) for n in ("age", "age-keygen", "rage", "sops", "gopass", "passage", "bao", "vault", "fnox", "fnox-lite", "secretspec", "rbw", "rbw-agent", "dotenvx", "bun", "bw")},
}
json.dump(lock, open("/out/tools.lock.json", "w"), indent=1)
print(len(arts), "artifacts;", sum("matched" in a["checksum"] for a in arts), "verified against a published checksum")
for a in arts: print(a["tool"], a["version"], a["checksum"][:40])
PY
