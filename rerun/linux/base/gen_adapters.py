#!/usr/bin/env python3
"""Writes adapters.json for runner.py. One case per (tool, configuration, op). Dummy data only.
Version strings come from each tool's own version output inside this container."""
import json, os, re, subprocess, sys

ST = "/bench/stores"
BASE = {"PATH": "/opt/tools/bin:/usr/bin:/bin", "HOME": "/bench/home", "LANG": "C.UTF-8"}
N = [f"BENCH_TOKEN_{i:02d}" for i in range(1, 6)]
N1, BIG = N[0], "BENCH_BIG_4K"
PRINTENV = "/usr/bin/printenv"
T = "/opt/tools/bin/"


def ver(argv, rx=r"(\d+\.\d+(?:\.\d+)?[\w.-]*)", env=None):
    try:
        p = subprocess.run(argv, env={**BASE, **(env or {})}, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        m = re.search(rx, p.stdout + p.stderr)
        return m.group(1) if m else "unknown"
    except Exception as e:  # noqa
        return "unknown"


cases = []


def add(id_, tool, version, backend, op, argv, notes, env=None, cwd=None, expect=None, masked=False):
    if expect is None:
        expect = {"get1": [N1], "get5": N, "get1big": [BIG], "run1": [N1], "floor": []}[op]
    c = {"id": id_, "tool": tool, "version": version, "backend": backend, "op": op, "argv": argv, "env": env or {},
         "expect": expect, "masked": masked, "notes": notes}
    if cwd:
        c["cwd"] = cwd
    cases.append(c)


def loop5(*cmd):
    """Five separate calls from one /bin/sh, for tools with no multi-value read."""
    return ["/bin/sh", "-c", 'for n in "$@"; do ' + " ".join(cmd) + ' "$n" || exit 1; echo; done', "sh"] + N


LOOP_NOTE = " get5 = five separate calls from one /bin/sh loop (the tool has no multi-value read); compare with sh-floor."
KEY = f"{ST}/agekey/key.txt"

# ---------- floors
add("sh-floor", "(process start)", "-", "-", "floor", ["/bin/sh", "-c", "true"], "cost of the /bin/sh -c wrapper used by pipe and loop cases")
add("bash-floor", "(process start)", "-", "-", "floor", ["/bin/bash", "-c", "true"], "cost of starting bash, the interpreter of our bash CLI, pass and passage")

# ---------- ours
ours_env = {"SECRETS_DIR": f"{ST}/ours/sdir", "AGE_KEY": KEY, "SECRETS_STATE_DIR": f"{ST}/ours/state"}
fv = ver(["/opt/ours/secrets-fast", "--version"])
fnote = ("secrets-fast (static musl Rust binary), X25519 identity file, store/all.env.age holds all 51 values in one age file; "
         "no agent, no cache, each call decrypts the file; appends one line per read to access.log in SECRETS_STATE_DIR.")
add("ours-fast-get1", "secrets-fast", fv, "soft", "get1", ["/opt/ours/secrets-fast", "get", N1], fnote, ours_env)
add("ours-fast-get5", "secrets-fast", fv, "soft", "get5", ["/opt/ours/secrets-fast", "get"] + N, fnote + " One call, NAME=value lines.", ours_env)
add("ours-fast-get1big", "secrets-fast", fv, "soft", "get1big", ["/opt/ours/secrets-fast", "get", BIG], fnote, ours_env)
pq_env = {"SECRETS_DIR": f"{ST}/pq/sdir", "AGE_KEY": f"{ST}/pq/key.txt", "SECRETS_STATE_DIR": f"{ST}/pq/state"}
add("ours-fast-pq-get1", "secrets-fast", fv, "soft", "get1", ["/opt/ours/secrets-fast", "get", N1],
    "EXTRA: same reader, store encrypted to a post-quantum hybrid ML-KEM-768+X25519 key (what age-keygen 1.4.0 makes by default). Not the author's production key type.", pq_env)
bv = open("/opt/ours/VERSION").read().strip()
bash_env = {**ours_env, "SECRETS_BACKEND": "age"}
bnote = ("bash CLI, SECRETS_BACKEND=age, shells out to the age binary (same age as the baseline row), then awk; "
         "appends one line per read to access.log.")
add("ours-bash-get1", "secrets (bash)", bv, "soft", "get1", ["/opt/ours/bin/secrets-get", N1], bnote, bash_env)
add("ours-bash-get1big", "secrets (bash)", bv, "soft", "get1big", ["/opt/ours/bin/secrets-get", BIG], bnote, bash_env)
add("ours-bash-get5", "secrets (bash)", bv, "soft", "get5", ["/opt/ours/bin/secrets-run", "--no-mask"] + N + ["--", PRINTENV] + N,
    bnote + " No multi-value get exists; this is 'secrets run N1..N5 -- printenv N1..N5', which decrypts the store once per name (5 decrypts).", bash_env)
add("ours-bash-run1", "secrets (bash)", bv, "soft", "run1", ["/opt/ours/bin/secrets-run", "--no-mask", N1, "--", PRINTENV, N1],
    bnote + " secrets run --no-mask: value exported into the child's environment, child exec'd directly.", bash_env)
add("ours-bash-run1-masked", "secrets (bash)", bv, "soft", "run1", ["/opt/ours/bin/secrets-run", "--mask", N1, "--", PRINTENV, N1],
    bnote + " secrets run --mask (the default inside an agent shell): child output piped through a perl filter that replaces the value with [secret:NAME].",
    bash_env, masked=True)

# ---------- baselines
av = ver([T + "age", "--version"])
add("age-wholefile", "age", av, "soft", "get5", [T + "age", "-d", "-i", KEY, f"{ST}/age/all.env.age"],
    "BASELINE: age CLI decrypts the whole 51-value file to stdout (no lookup, no validation). Same file format and key as ours.")
add("age-pipe-get1", "age", av, "soft", "get1", ["/bin/sh", "-c", f"{T}age -d -i {KEY} {ST}/age/all.env.age | sed -n 's/^{N1}=//p'"],
    "BASELINE: age -d piped through sed inside /bin/sh to pull one value; includes the sh and sed process starts (see sh-floor).")
add("age-pq-wholefile", "age", av, "soft", "get5", [T + "age", "-d", "-i", f"{ST}/pq/key.txt", f"{ST}/pq/sdir/store/all.env.age"],
    "EXTRA BASELINE: whole-file decrypt with a post-quantum hybrid key (age-keygen 1.4.0 default).")
rv = ver([T + "rage", "--version"])
add("rage-wholefile", "rage", rv, "soft", "get5", [T + "rage", "-d", "-i", KEY, f"{ST}/rage/all.env.age"],
    "BASELINE: rage (Rust age) decrypts the whole 51-value file to stdout.")
add("rage-pipe-get1", "rage", rv, "soft", "get1", ["/bin/sh", "-c", f"{T}rage -d -i {KEY} {ST}/rage/all.env.age | sed -n 's/^{N1}=//p'"],
    "BASELINE: rage -d piped through sed inside /bin/sh; includes the sh and sed process starts.")
gv = ver(["/usr/bin/gpg", "--version"])
gpg_env = {"GNUPGHOME": f"{ST}/gnupg"}
add("gpg-wholefile", "gpg", gv, "daemon", "get5", ["/usr/bin/gpg", "--batch", "-q", "-d", f"{ST}/gpg/all.env.gpg"],
    "BASELINE: gpg decrypts the whole 51-value file; throwaway ed25519/cv25519 key without passphrase, gpg-agent already running (Ubuntu 24.04 distro gnupg).", gpg_env)

# ---------- sops
sv = ver([T + "sops", "--version", "--disable-version-check"])
sops_env = {"SOPS_AGE_KEY_FILE": KEY}
snote = "SOPS with one age recipient, dotenv-format file with 51 values (each value encrypted separately, one data key, MAC over the file). No agent or keyservice."
add("sops-get1", "sops", sv, "soft", "get1", [T + "sops", "decrypt", "--extract", f'["{N1}"]', f"{ST}/sops/secrets.env"], snote + " decrypt --extract.", sops_env)
add("sops-get1big", "sops", sv, "soft", "get1big", [T + "sops", "decrypt", "--extract", f'["{BIG}"]', f"{ST}/sops/secrets.env"], snote + " decrypt --extract.", sops_env)
add("sops-get5", "sops", sv, "soft", "get5", [T + "sops", "decrypt", f"{ST}/sops/secrets.env"], snote + " Whole-file decrypt in one call (all 51 values).", sops_env)
add("sops-run1", "sops", sv, "soft", "run1", [T + "sops", "exec-env", f"{ST}/sops/secrets.env", f"{PRINTENV} {N1}"],
    snote + " sops exec-env (sops itself starts the command through a shell; all 51 values are injected).", sops_env)

# ---------- gopass
gov = ver([T + "gopass", "--version"])
go_common = {"GOPASS_NO_NOTIFY": "true", "GOPASS_NO_REMINDER": "true"}
go_age = {**go_common, "GOPASS_HOMEDIR": f"{ST}/gopass-age", "GOPASS_AGE_PASSWORD": "bench-dummy-passphrase"}
add("gopass-age-noagent-get1", "gopass", gov, "soft", "get1", [T + "gopass", "show", "-o", N1],
    "gopass age backend WITHOUT its agent: the age identity file is scrypt-wrapped (work factor 18, gopass default) and is unwrapped on every call with "
    "GOPASS_AGE_PASSWORD. Shown for reference; the agent rows are gopass configured the fast way. fs storage, autosync off, one file per secret.", go_age)
go_agent = {**go_common, "GOPASS_HOMEDIR": f"{ST}/gopass-age-agent"}
ganote = "gopass age backend with 'gopass age agent' running and unlocked (age.agent-enabled=true): the agent holds the unwrapped identity in memory. fs storage, autosync off, one age file per secret."
add("gopass-age-agent-get1", "gopass", gov, "daemon", "get1", [T + "gopass", "show", "-o", N1], ganote, go_agent)
add("gopass-age-agent-get1big", "gopass", gov, "daemon", "get1big", [T + "gopass", "show", "-o", BIG], ganote, go_agent)
add("gopass-age-agent-get5", "gopass", gov, "daemon", "get5", loop5(T + "gopass", "show", "-o"), ganote + LOOP_NOTE, go_agent)
add("gopass-age-agent-run1", "gopass", gov, "daemon", "run1", [T + "gopass", "env", N1, "--", PRINTENV, N1], ganote + " gopass env.", go_agent)
go_gpg = {**go_common, "GOPASS_HOMEDIR": f"{ST}/gopass-gpg", "GNUPGHOME": f"{ST}/gnupg"}
ggnote = "gopass default gpg backend (gpgcli), throwaway key without passphrase, gpg-agent already running, fs storage, autosync off."
add("gopass-gpg-get1", "gopass", gov, "daemon", "get1", [T + "gopass", "show", "-o", N1], ggnote, go_gpg)
add("gopass-gpg-get5", "gopass", gov, "daemon", "get5", loop5(T + "gopass", "show", "-o"), ggnote + LOOP_NOTE, go_gpg)
add("gopass-gpg-run1", "gopass", gov, "daemon", "run1", [T + "gopass", "env", N1, "--", PRINTENV, N1], ggnote + " gopass env.", go_gpg)

# ---------- pass / passage
pv = ver(["/usr/bin/dpkg-query", "-W", "-f", "${Version}", "pass"])
pass_env = {"GNUPGHOME": f"{ST}/gnupg", "PASSWORD_STORE_DIR": f"{ST}/pass"}
pnote = "pass (Ubuntu 24.04 package, bash script over gpg), throwaway gpg key without passphrase, gpg-agent already running, one gpg file per secret, no git."
add("pass-get1", "pass", pv, "daemon", "get1", ["/usr/bin/pass", "show", N1], pnote, pass_env)
add("pass-get1big", "pass", pv, "daemon", "get1big", ["/usr/bin/pass", "show", BIG], pnote, pass_env)
add("pass-get5", "pass", pv, "daemon", "get5", loop5("/usr/bin/pass", "show"), pnote + LOOP_NOTE, pass_env)
passage_env = {"PASSAGE_DIR": f"{ST}/passage/store", "PASSAGE_IDENTITIES_FILE": KEY}
panote = "passage 1.7.4a0 (bash script over the age binary), plain X25519 identity file, one age file per secret, no git."
add("passage-get1", "passage", "1.7.4a0", "soft", "get1", [T + "passage", "show", N1], panote, passage_env)
add("passage-get1big", "passage", "1.7.4a0", "soft", "get1big", [T + "passage", "show", BIG], panote, passage_env)
add("passage-get5", "passage", "1.7.4a0", "soft", "get5", loop5(T + "passage", "show"), panote + LOOP_NOTE, passage_env)

# ---------- fnox
fxv = ver([T + "fnox", "--version"])
for tag, backend, d, extra, note in (
    ("fnox-age", "soft", "fnox", {"FNOX_DAEMON": "off"},
     "fnox age provider, FNOX_AGE_KEY_FILE identity, 51 values each stored as its own age ciphertext inside fnox.toml, daemon off."),
    ("fnox-daemon", "daemon", "fnox-daemon", {},
     "fnox age provider with its in-memory daemon ([daemon] enabled = true), cache prewarmed: values are served from the daemon's memory over a unix socket, no decrypt per call.")):
    e = {"FNOX_AGE_KEY_FILE": KEY, **extra}
    cwd = f"{ST}/{d}"
    add(f"{tag}-get1", "fnox", fxv, backend, "get1", [T + "fnox", "get", N1], note, e, cwd)
    add(f"{tag}-get1big", "fnox", fxv, backend, "get1big", [T + "fnox", "get", BIG], note, e, cwd)
    add(f"{tag}-get5", "fnox", fxv, backend, "get5", [T + "fnox", "export"], note + " get5 = 'fnox export', one call, all 51 values (no multi-name get).", e, cwd)
    add(f"{tag}-run1", "fnox", fxv, backend, "run1", [T + "fnox", "exec", "--", PRINTENV, N1], note + " fnox exec (injects all 51).", e, cwd)

# ---------- dotenvx
dv = ver([T + "dotenvx", "--version"])
dnote = ("dotenvx standalone binary, .env with 51 values each encrypted (secp256k1 ECIES), private key in plaintext .env.keys next to it. "
         "Every command decrypts all 51 values; a 1-value file took about 0.3 s in a manual check, so most of the time is per-value work.")
dcwd = f"{ST}/dotenvx"
add("dotenvx-get1", "dotenvx", dv, "soft", "get1", [T + "dotenvx", "get", N1, "-f", ".env"], dnote, cwd=dcwd)
add("dotenvx-get1big", "dotenvx", dv, "soft", "get1big", [T + "dotenvx", "get", BIG, "-f", ".env"], dnote, cwd=dcwd)
add("dotenvx-get5", "dotenvx", dv, "soft", "get5", [T + "dotenvx", "get", "-f", ".env"], dnote + " get5 = 'dotenvx get' with no key: all values as JSON in one call.", cwd=dcwd)
add("dotenvx-run1", "dotenvx", dv, "soft", "run1", [T + "dotenvx", "run", "-f", ".env", "--", PRINTENV, N1], dnote, cwd=dcwd)

# ---------- psst
psv = ver([T + "psst", "--version"])
ps_env = {"PSST_PASSWORD": "bench-dummy-passphrase"}
psnote = ("psst-cli on Bun 1.4.5, local SQLite vault (AES-256-GCM). No OS keychain in the container, so the documented headless fallback is used: "
          "PSST_PASSWORD environment variable.")
pscwd = f"{ST}/psst"
add("psst-get1", "psst", psv, "soft", "get1", [T + "psst", "get", N1], psnote, ps_env, pscwd)
add("psst-get1big", "psst", psv, "soft", "get1big", [T + "psst", "get", BIG], psnote, ps_env, pscwd)
add("psst-get5", "psst", psv, "soft", "get5", [T + "psst", "export"], psnote + " get5 = 'psst export', one call, all 51 values.", ps_env, pscwd)
add("psst-run1", "psst", psv, "soft", "run1", [T + "psst", N1, "--no-mask", "--", PRINTENV, N1], psnote + " 'psst NAME --no-mask -- cmd'.", ps_env, pscwd)
add("psst-run1-masked", "psst", psv, "soft", "run1", [T + "psst", N1, "--", PRINTENV, N1], psnote + " Default: output masked as [REDACTED].", ps_env, pscwd, masked=True)

# ---------- secretspec
ssv = ver([T + "secretspec", "--version"])
sscwd = f"{ST}/secretspec"
kp = f"kdbx:{ST}/secretspec/secrets.kdbx?keyfile={ST}/secretspec/kdbx.key"
for tag, prov, note in (
    ("secretspec-dotenv", "dotenv", "secretspec with its dotenv provider: values are PLAINTEXT in .env (no encryption at rest). Its keyring provider needs a Secret Service, absent in the container."),
    ("secretspec-kdbx", kp, "secretspec with its built-in KeePass KDBX provider, key file only, database created by secretspec itself with its default KDF settings.")):
    add(f"{tag}-get1", "secretspec", ssv, "soft", "get1", [T + "secretspec", "get", N1, "--provider", prov], note, cwd=sscwd)
    add(f"{tag}-get1big", "secretspec", ssv, "soft", "get1big", [T + "secretspec", "get", BIG, "--provider", prov], note, cwd=sscwd)
    add(f"{tag}-get5", "secretspec", ssv, "soft", "get5", [T + "secretspec", "export", "--provider", prov], note + " get5 = 'secretspec export', one call, all 51 values.", cwd=sscwd)
    add(f"{tag}-run1", "secretspec", ssv, "soft", "run1", [T + "secretspec", "run", "--provider", prov, "--", PRINTENV, N1], note + " secretspec run (injects all 51).", cwd=sscwd)

# ---------- varlock
vv = ver([T + "varlock", "--version"])
vnote = ("varlock standalone binary, .env.schema + .env.local with 51 values each encrypted by 'varlock encrypt' (device-local encryption). In the container this is the "
         "file-based fallback (no TPM tools, no Secret Service): the key is a JSON file under ~/.config/varlock/local-encrypt/keys. Telemetry disabled.")
vcwd = f"{ST}/varlock"
add("varlock-get1", "varlock", vv, "soft", "get1", [T + "varlock", "printenv", N1], vnote, cwd=vcwd)
add("varlock-get1big", "varlock", vv, "soft", "get1big", [T + "varlock", "printenv", BIG], vnote, cwd=vcwd)
add("varlock-get5", "varlock", vv, "soft", "get5", [T + "varlock", "load", "--format", "env"], vnote + " get5 = 'varlock load --format env', one call, all 51 values.", cwd=vcwd)
add("varlock-run1", "varlock", vv, "soft", "run1", [T + "varlock", "run", "--no-redact-stdout", "--", PRINTENV, N1], vnote + " varlock run --no-redact-stdout.", cwd=vcwd)
add("varlock-run1-masked", "varlock", vv, "soft", "run1", [T + "varlock", "run", "--", PRINTENV, N1], vnote + " Default for piped output: redacted.", cwd=vcwd, masked=True)

# ---------- keepassxc
K = "/opt/tools/keepassxc/usr/bin/keepassxc-cli"
kv = ver([K, "--version"])
kinfo = open(f"{ST}/keepassxc/kdf-info.txt").read()
kdfs = re.findall(r"== (\S+)[\s\S]*?KDF: ([^\n]+)", kinfo)
kcwd = f"{ST}/keepassxc"
for db, kdf in kdfs:
    tag = "keepassxc-" + ("default" if db.startswith("default") else "t100")
    how = "db-create defaults" if db.startswith("default") else "db-create -t 100 (lowest decryption-time target the CLI accepts)"
    note = f"keepassxc-cli from the official 2.8.0 AppImage (extracted), key file only (--no-password), database made with {how}; KDF as reported by db-info: {kdf}. One entry per secret."
    base = [K, "show", "-q", "-s", "-a", "Password", "--no-password", "-k", "kp.key", db]
    add(f"{tag}-get1", "keepassxc-cli", kv, "soft", "get1", base + [N1], note, cwd=kcwd)
    add(f"{tag}-get1big", "keepassxc-cli", kv, "soft", "get1big", base + [BIG], note, cwd=kcwd)
    add(f"{tag}-get5", "keepassxc-cli", kv, "soft", "get5", [K, "export", "-q", "--no-password", "-k", "kp.key", "-f", "csv", db],
        note + " get5 = 'export -f csv', one unlock, whole database (no multi-entry show).", cwd=kcwd)

# ---------- vault / openbao dev servers
for tag, tool, binary, port, home in (("vault", "vault", T + "vault", 8200, f"{ST}/vault"), ("openbao", "openbao", T + "bao", 8300, f"{ST}/bao")):
    v = ver([binary, "version"], r"v(\d+\.\d+\.\d+)")
    addr = f"http://127.0.0.1:{port}"
    e = {"VAULT_ADDR": addr, "VAULT_TOKEN": "bench-root-token", "HOME": home}
    note = (f"{tool} dev server in the same container (in-memory storage, unsealed, root token, plain HTTP on 127.0.0.1:{port}), KV v2, one secret 'secret/bench' with 51 fields. "
            "The server process holds every value decrypted in memory; a dev server is not a production configuration.")
    add(f"{tag}-cli-get1", tool, v, "server", "get1", [binary, "kv", "get", "-mount=secret", f"-field={N1}", "bench"], note + " CLI kv get -field.", e)
    add(f"{tag}-cli-get1big", tool, v, "server", "get1big", [binary, "kv", "get", "-mount=secret", f"-field={BIG}", "bench"], note + " CLI kv get -field.", e)
    add(f"{tag}-cli-get5", tool, v, "server", "get5", [binary, "kv", "get", "-mount=secret", "-format=json", "bench"], note + " CLI kv get -format=json, one call, all 51 fields.", e)
    cv = ver(["/usr/bin/curl", "--version"])
    add(f"{tag}-curl-get5", tool + " (raw HTTP)", v, "server", "get5", ["/usr/bin/curl", "-s", "-H", f"@{home}/hdr", f"{addr}/v1/secret/data/bench"],
        note + f" HTTP FLOOR: one curl {cv} GET, raw JSON body with all 51 fields, no extraction.", {})
    add(f"{tag}-curl-jq-get1", tool + " (raw HTTP)", v, "server", "get1",
        ["/bin/sh", "-c", f"/usr/bin/curl -s -H @{home}/hdr {addr}/v1/secret/data/bench | /usr/bin/jq -j .data.data.{N1}"],
        note + " HTTP FLOOR: curl piped to jq inside /bin/sh; includes the sh and jq process starts (see sh-floor).", {})

extra = "/bench/extra_adapters.py"
if os.path.exists(extra):
    exec(open(extra).read())

json.dump({"fixture": "/bench/fixture.env", "base_env": BASE, "cases": cases}, open(sys.argv[1], "w"), indent=1)
print(f"wrote {sys.argv[1]}: {len(cases)} cases", file=sys.stderr)
