#!/usr/bin/env python3
"""gen_cases.py: the ONE adapter generator for agent-secrets-bench v0.2 (macOS and Linux).

  gen_cases.py mac|linux OUT.json [--secrets-fast PATH]

One case-id scheme on both machines:  TOOL.CONFIG.OP[.SHAPE]
  OP    = floor get1 get5 dump get1big run1 run1-masked run5 miss wrongkey cold par20
  SHAPE = s500 | s5000 | scope5 (scale cases, op get1)
Every row carries the protocol's columns: key_at_rest, resident, version, artifact (+ sha256 when the file is
present at generation time; the coordinator re-hashes it at session start), exact argv, mode (default or
non-default with the exact setting), plus composition, author, provenance and notes.

Paths use the coordinator's placeholders: {entrant} {state} {home} {tmp} {child} {nonce} {tools} {bin}.
Tool artifacts are staged per tool under RUNROOT/tools/<tool>/ ("coord.py stage"). The secrets-fast entrant is
pluggable: --secrets-fast PATH (stage it as tools/secrets-fast/secrets-fast).

provenance values:
  "self-tested"            executed by selftest.py through this harness (see SELFTEST.md)
  "round-1 argv"           same argv shape that validated in round 1 on that machine, ported to the new layout
  "audit fix, unverified"  changed per the round-1 audit, never executed
  "new, unverified"        new row, never executed
  "v0.3 fix, unverified"   setup or argv changed in v0.3 (round2/v03/FIXES.md); piloted, not yet run in a session
Setup steps exist only for entrants marked setup="written"; the others say what is missing.
No fixture value ever appears in this file: values reach a setup step on stdin only.
"""
import hashlib, json, os, sys

N5 = [f"BENCH_TOKEN_{i:02d}" for i in range(1, 6)]
N1, BIG, MISS = N5[0], "BENCH_BIG_4K", "BENCH_MISSING_99"
SHAPES = {"s500": ("s500", "BENCH_S500_0500"), "s5000": ("s5000", "BENCH_S5000_5000"), "scope5": ("scope5", "BENCH_SC5_20")}
KEY_AT_REST = {"plaintext file", "passphrase-wrapped", "Secure Enclave no prompt", "Secure Enclave with prompt", "OS keychain", "server"}
RESIDENT = {"none", "agent", "daemon", "server"}
DUMMY_PASS = "bench-dummy-passphrase"   # a dummy passphrase for throwaway keys, passed by environment only


def sha(p):
    try:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        return h.hexdigest()
    except OSError:
        return None


class Gen:
    def __init__(self, machine, sf_path):
        self.m = machine
        self.cases, self.entrants, self.skipped = [], {}, []
        self.sf_path = sf_path

    def entrant(self, name, tool, setup=None, daemons=None, setup_status="written", author=False):
        self.entrants[name] = {"tool": tool, "author": author, "setup": setup or [], "daemons": daemons or [],
                               "setup_status": setup_status}

    def add(self, entrant, tool, config, op, argv, *, version, artifact, key, resident, mode="default", env=None, cwd="",
            names=None, fixture="main", shape=None, mark=None, pre=None, composition=False, author=False,
            provenance="new, unverified", notes="", store_encrypted=True):
        assert key in KEY_AT_REST, key
        assert resident in RESIDENT, resident
        cid = f"{tool}.{config}.{op}" + (f".{shape}" if shape else "")
        if names is None:
            names = {"get1": [N1], "cold": [N1], "par20": [N1], "get1big": [BIG], "get5": N5, "run1": [N1], "run1-masked": [N1],
                     "run5": N5, "miss": [MISS], "wrongkey": [N1], "dump": [], "floor": []}[op]
        art_local = artifact if not artifact.startswith("{") else None
        self.cases.append({
            "id": cid, "machine": self.m, "entrant": entrant, "tool": tool, "config": config, "op": op, "shape": shape,
            "version": version, "artifact": artifact, "artifact_sha256": sha(art_local) if art_local else None,
            "key_at_rest": key, "resident": resident, "store_encrypted": store_encrypted, "mode": mode, "argv": argv,
            "env": env or {}, "cwd": cwd, "names": names, "fixture": fixture, "mark": mark, "pre": pre,
            "composition": composition, "author": author, "provenance": provenance, "notes": notes})


def child(names, raw=False):
    return ["{child}", "{nonce}"] + (["--raw"] if raw else []) + names


def build(machine, sf_path):
    g = Gen(machine, sf_path)
    mac = machine == "mac"
    AGE = "/opt/homebrew/bin/age" if mac else "/opt/tools/bin/age"
    # Linux image ships age 1.4.0, whose age-keygen makes post-quantum hybrid keys by default; the owner's keys and
    # round 1 use classic X25519, and the round-1 reader would fall back to `age` on PATH for a PQ key.
    AGEKG = AGE + "-keygen" + ("" if mac else " -pq=false")
    # age-plugin-batchpass and age-plugin-se are looked up on PATH. v0.3 fix (Linux): the image's age install copied only age
    # and age-keygen to /opt/tools/bin; the plugin is in the unpacked v1.4.0 release next to the same age binary (same sha256).
    AGEDIR = os.path.dirname(AGE) if mac else "/opt/dl/age/age"
    AGEV = "1.3.2 (Homebrew, pinned)" if mac else "1.4.0 (bench image)"
    SH = "/bin/sh"
    BASH = "/bin/bash"
    TRUE = "/usr/bin/true"

    # ---------------------------------------------------------------- floors (reference rows, never ranked)
    g.entrant("floors", "(floors)")
    for cfg, argv, note in (("true", [TRUE], "cost of starting any process"),
                            ("sh", [SH, "-c", "true"], "cost of the /bin/sh -c wrapper used by composition rows"),
                            ("bash", [BASH, "-c", "true"], "cost of starting bash (our bash tool, pass and passage are bash scripts)"),
                            ("child", child([N1]), "the shared child program alone, no secret in its environment")):
        g.add("floors", "floor", cfg, "floor", argv, version="-", artifact=argv[0], key="plaintext file", resident="none",
              provenance="self-tested", notes=note + "; reference row, not ranked, no floor-subtracted numbers")

    # ---------------------------------------------------------------- ours: secrets-fast (author entrant, pluggable)
    SF = "{tools}/secrets-fast/secrets-fast"
    sfv = "pluggable: version from --version at session start"
    sf_setup = [
        {"argv": [SH, "-c", f"mkdir -p {{entrant}}/keys {{entrant}}/soft/store && {AGEKG} -o {{entrant}}/keys/soft.key 2>/dev/null && "
                            f"{AGE} -e -i {{entrant}}/keys/soft.key -o {{entrant}}/soft/store/all.env.age"], "stdin": "fixture:main"},
        {"argv": [SH, "-c", f"mkdir -p {{entrant}}/s500/store && {AGE} -e -i {{entrant}}/keys/soft.key -o {{entrant}}/s500/store/all.env.age"], "stdin": "fixture:s500"},
        {"argv": [SH, "-c", f"mkdir -p {{entrant}}/s5000/store && {AGE} -e -i {{entrant}}/keys/soft.key -o {{entrant}}/s5000/store/all.env.age"], "stdin": "fixture:s5000"},
        {"argv": [SH, "-c", f"mkdir -p {{entrant}}/wrong/store && {AGEKG} -o {{tmp}}/other.key 2>/dev/null && "
                            f"{AGE} -e -i {{tmp}}/other.key -o {{entrant}}/wrong/store/all.env.age && /usr/bin/find {{tmp}}/other.key -delete"], "stdin": "fixture:main"},
        {"argv": [SH, "-c", f"{AGEKG} -o {{tmp}}/foreign.key 2>/dev/null && mkdir -p {{entrant}}/scope5/store"], "stdin": ""},
    ]
    for k in range(1, 6):  # scopes 2 and 4: encrypted to a key this machine does not keep
        kf = "{tmp}/foreign.key" if k in (2, 4) else "{entrant}/keys/soft.key"
        sf_setup.append({"argv": [SH, "-c", f"{AGE} -e -i {kf} -o {{entrant}}/scope5/store/scope{k}.env.age"], "stdin": f"fixture:scope5-{k}"})
    sf_setup.append({"argv": ["/usr/bin/find", "{tmp}/foreign.key", "-delete"], "stdin": ""})
    sf_setup.append({"argv": [SH, "-c", f"{AGEKG} -o {{tmp}}/pw.key 2>/dev/null && {AGE}-keygen -y {{tmp}}/pw.key > {{entrant}}/keys/pw.pub && "
                                         f"{AGE} -e -j batchpass -o {{entrant}}/keys/pw.key.age < {{tmp}}/pw.key && /usr/bin/find {{tmp}}/pw.key -delete && "
                                         f"mkdir -p {{entrant}}/pw/store"], "env": {"AGE_PASSPHRASE": DUMMY_PASS, "PATH": AGEDIR + ":/usr/bin:/bin"}, "stdin": "", "label": "pwkey"})
    sf_setup.append({"argv": [SH, "-c", f"{AGE} -e -R {{entrant}}/keys/pw.pub -o {{entrant}}/pw/store/all.env.age"], "stdin": "fixture:main", "label": "pwkey"})
    if mac:
        sf_setup.append({"argv": [SH, "-c", "mkdir -p {entrant}/se/store && /opt/homebrew/bin/age-plugin-se keygen --access-control none "
                                            "--recipient-type tag -o {entrant}/keys/se.key >/dev/null 2>&1 && "
                                            f"{AGE} -e -i {{entrant}}/keys/se.key -o {{entrant}}/se/store/all.env.age"],
                         "env": {"PATH": "/opt/homebrew/bin:/usr/bin:/bin"}, "stdin": "fixture:main", "label": "se"})
    g.entrant("secrets-fast", "secrets-fast", sf_setup, author=True)

    def sfenv(variant, key="soft.key"):
        return {"SECRETS_DIR": f"{{entrant}}/{variant}", "AGE_KEY": f"{{entrant}}/keys/{key}", "SECRETS_STATE_DIR": "{state}",
                "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": "/usr/bin:/bin"}

    sfcfgs = [("soft", "soft.key", "plaintext file", "X25519 identity file (no passphrase)")]
    if mac:
        sfcfgs.append(("se-tag", "se.key", "Secure Enclave no prompt",
                       "Secure Enclave tag key (age-plugin-se 0.2.1 keygen --access-control none --recipient-type tag), store written by age 1.3.2"))
    for cfg, key, kar, how in sfcfgs:
        variant = "soft" if cfg == "soft" else "se"
        prov = "self-tested"
        common = dict(version=sfv, artifact=SF, key=kar, resident="none", author=True, provenance=prov)
        nb = f"{how}; one scope file, 51 values; per-case state dir (fresh access.log and index per case)"
        for op, argv in (("get1", [SF, "get", N1]), ("get5", [SF, "get"] + N5), ("get1big", [SF, "get", BIG]),
                         ("miss", [SF, "get", MISS]), ("par20", [SF, "get", N1])):
            g.add("secrets-fast", "secrets-fast", cfg, op, argv, env=sfenv(variant, key), notes=nb, **common)
        g.add("secrets-fast", "secrets-fast", cfg, "cold", [SF, "get", N1], env=sfenv(variant, key),
              pre=[["/usr/bin/find", "{state}", "-mindepth", "1", "-delete"]],
              notes=nb + "; before each sample the state dir (scope index, logs) is emptied untimed; no daemon exists", **common)
        g.add("secrets-fast", "secrets-fast", cfg, "wrongkey", [SF, "get", N1], env=sfenv("wrong", key), notes="store encrypted to a key this machine does not hold", **common)
        for op, nm in (("run1", [N1]), ("run5", N5)):
            g.add("secrets-fast", "secrets-fast", cfg, op, [SF, "run"] + nm + ["--"] + child(nm), env=sfenv(variant, key),
                  **{**common, "provenance": "new, unverified"},
                  notes=nb + "; ASSUMED CLI of the rebuilt product (`run NAME... -- CMD`); the round-1 binary has no run command and fails this row")
        g.add("secrets-fast", "secrets-fast", cfg, "run1-masked", [SF, "run", "--mask", N1, "--"] + child([N1], raw=True), env=sfenv(variant, key),
              mark=r"\[secret:BENCH_TOKEN_01\]", **{**common, "provenance": "new, unverified"},
              notes=nb + "; ASSUMED CLI (`run --mask`) and mark [secret:NAME] (the bash tool's mark); adjust when the rebuilt product lands")
    # the composition row gets its own config name so ids stay unique
    for cfg, key, kar, _ in sfcfgs:
        variant = "soft" if cfg == "soft" else "se"
        g.add("secrets-fast", "secrets-fast", cfg + "-shcomp", "run1", [SH, "-c", f'{N1}="$({SF} get {N1})" exec "$@"', "sh"] + child([N1]),
              env=sfenv(variant, key), composition=True, version=sfv, artifact=SF, key=kar, resident="none", author=True,
              provenance="self-tested", notes="COMPOSITION, not a feature: /bin/sh command substitution into the child's environment, no masking; never ranked")
    for shape, (fx, name) in SHAPES.items():
        g.add("secrets-fast", "secrets-fast", "soft", "get1", [SF, "get", name], env=sfenv(fx), names=[name], fixture=fx, shape=shape,
              version=sfv, artifact=SF, key="plaintext file", resident="none", author=True, provenance="self-tested",
              notes={"s500": "one scope, 500 values", "s5000": "one scope, 5000 values",
                     "scope5": "5 scope files of 20 values; scopes 2 and 4 are encrypted to a key this machine does not hold; target in scope 5"}[shape])
    g.add("secrets-fast", "secrets-fast", "pwkey", "get1",
          [SH, "-c", f'{AGE} -d -j batchpass {{entrant}}/keys/pw.key.age | AGE_KEY=/dev/stdin exec {SF} get {N1}'],
          env={**sfenv("pw"), "AGE_PASSPHRASE": DUMMY_PASS, "PATH": AGEDIR + ":/usr/bin:/bin"}, composition=True, version=sfv, artifact=SF, key="passphrase-wrapped",
          resident="none", author=True, provenance="self-tested", mode="non-default: identity wrapped with age-plugin-batchpass, scrypt work factor 18",
          notes="EQUAL-PROTECTION row: passphrase-wrapped identity unwrapped per call (scrypt) and piped in. The round-1 binary rejects "
                "AGE_KEY=/dev/stdin ('no age identity'), so this row FAILS on it: unsupported, not faked")

    # ================================================================ RIVALS (setup ported 2026-12-02 in harness-next)
    # Paths: on the Mac every rival is staged into RUNROOT/tools by stage_rivals.sh (layout below). On Linux the rows
    # use the bench image's own install (/opt/tools, /opt/ours, distro pass), as the age rows already do, so nothing
    # needs staging there except secrets-fast.
    # Setup steps run inside the entrant's own boundary (sandbox-exec profile on the Mac, own uid on Linux). Fixture
    # plaintext reaches them on stdin only and travels through pipes and shell builtins (printf), never argv.
    # Anything a step starts (gpg-agent, gopass agent, Vaultwarden, rbw-agent) is stopped by that same step.
    # Long-lived processes for the timed rows are entrant "daemons": a /bin/sh supervisor whose TERM trap stops what
    # the tool daemonized on its own (the spawner only signals its own process group at quit).
    def T(s, **kw):
        for k, v in kw.items():
            s = s.replace("<" + k + ">", v)
        return s

    # varlock 1.25.0 default redaction, seen in the 2026-12-02 pilot on both machines: the first 2 characters of the value, then U+2592 blocks
    VARLOCK_MARK = "\\A[0-9a-f]{0,2}(?:\u2592)+\\Z"
    VARLOCK_MARK_NOTE = "mark = first 2 characters of the value kept, then U+2592 blocks (observed in the pilot); the 2 leading characters are a partial leak"
    AGEY = AGE + "-keygen"                                   # for -y only
    UB = "/usr/bin:/bin"
    TP = "/opt/homebrew/bin:" if mac else "/opt/tools/bin:"  # where age (and age-plugin-se) live
    SOFTKEY = T("mkdir -p {entrant}/keys && { [ -f {entrant}/keys/soft.key ] || <KG> -o {entrant}/keys/soft.key 2>/dev/null; } && pub=$(<AY> -y {entrant}/keys/soft.key)",
                KG=AGEKG, AY=AGEY)
    # Mac only: a Secure Enclave TAG identity, access control none (no prompt), same recipient type and age version
    # (1.3.2) as the secrets-fast and age entrants. The identity file holds only a wrapped handle for this Mac's chip.
    # An identity already in place (for example one pilot key copied in) is kept, so no second chip key is made.
    SEGEN = ("mkdir -p {entrant}/keys && { [ -f {entrant}/keys/se.key ] || /opt/homebrew/bin/age-plugin-se keygen --access-control none "
             "--recipient-type tag -o {entrant}/keys/se.key >/dev/null 2>&1; } && "
             "sepub=$(/usr/bin/sed -n 's/^# public key: //p' {entrant}/keys/se.key | /usr/bin/head -1) && [ -n \"$sepub\" ]")
    KCF = "{entrant}/kc/bench.keychain-db"

    def kc_setup(acct):
        """Throwaway keychain file inside the entrant dir (owner's test-suite method), never in the search list.
        Items go in through `security -i` with the value as hex on stdin (the owner's _kc_write method), never argv.
        Values over 1800 bytes are skipped (security -i line limit; only BENCH_BIG_4K, which no keychain row reads)."""
        return {"argv": [SH, "-c", T(
            "KC=<KC>; mkdir -p {entrant}/kc && { [ -f \"$KC\" ] || { /usr/bin/security create-keychain -p test \"$KC\" && "
            "/usr/bin/security set-keychain-settings \"$KC\"; }; } && /usr/bin/security unlock-keychain -p test \"$KC\" && u=<ACCT> && "
            "while IFS='=' read -r k v; do [ ${#v} -le 1800 ] || continue; h=$(printf '%s' \"$v\" | /usr/bin/od -An -v -tx1 | /usr/bin/tr -d ' \\n'); "
            "printf 'add-generic-password -A -a \"%s\" -s \"%s\" -X \"%s\" \"%s\"\\n' \"$u\" \"$k\" \"$h\" \"$KC\"; done | /usr/bin/security -i >/dev/null 2>&1; "
            "/usr/bin/security find-generic-password -a \"$u\" -s BENCH_TOKEN_50 \"$KC\" >/dev/null 2>&1", KC=KCF, ACCT=acct)],
            "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB}, "stdin": "fixture:main", "label": "keychain"}

    # unlock the throwaway keychain before any timed row (a locked keychain could raise a GUI prompt; rule 2)
    KC_DAEMON = {"argv": [SH, "-c", T("F={entrant}/kc/.unlocked; trap '/bin/rm -f $F; exit 0' TERM; /bin/rm -f $F; "
                                      "/usr/bin/security unlock-keychain -p test <KC> && : > $F; while :; do /bin/sleep 1 & wait $!; done", KC=KCF)],
                 "env": {"HOME": "{home}", "PATH": UB}, "ready": ["/bin/test", "-f", "{entrant}/kc/.unlocked"]}

    def idle_supervisor(start, stop, ready_file=None):
        """/bin/sh that runs START, then idles; on TERM it runs STOP (what the tool daemonized by itself)."""
        rf = (f"/bin/rm -f {ready_file}; " if ready_file else "")
        touch = (f" && : > {ready_file}" if ready_file else "")
        return (f"trap '{stop}; " + (f"/bin/rm -f {ready_file}; " if ready_file else "") + "exit 0' TERM; " + rf
                + f"{{ {start}; }}{touch}; while :; do /bin/sleep 1 & wait $!; done")

    # ---------------------------------------------------------------- ours: bash secrets (author)
    BBIN = "{tools}/secrets-bash/bin" if mac else "/opt/ours/bin"
    BG, BR = BBIN + "/secrets-get", BBIN + "/secrets-run"
    bsetup = [{"argv": [SH, "-c", T(SOFTKEY + " && mkdir -p {entrant}/soft/store && <AGE> -e -i {entrant}/keys/soft.key -o {entrant}/soft/store/all.env.age", AGE=AGE)],
               "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}, "stdin": "fixture:main"}]
    if mac:
        bsetup.append(kc_setup("$(/usr/bin/id -un)"))
    g.entrant("secrets-bash", "secrets (bash)", bsetup, daemons=[KC_DAEMON] if mac else [])
    benv = {"SECRETS_BACKEND": "age", "SECRETS_DIR": "{entrant}/soft", "AGE_KEY": "{entrant}/keys/soft.key", "SECRETS_STATE_DIR": "{state}",
            "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}
    bcom = dict(version="2.0.0", artifact=BG, key="plaintext file", resident="none", author=True, env=benv,
                mode="non-default: SECRETS_BACKEND=age" if mac else "default")
    g.add("secrets-bash", "secrets-bash", "soft", "get1", [BG, N1], provenance="round-1 argv", notes="bash script, spawns age per read", **bcom)
    g.add("secrets-bash", "secrets-bash", "soft", "get1big", [BG, BIG], provenance="round-1 argv", notes="bash script", **bcom)
    g.add("secrets-bash", "secrets-bash", "soft", "get5", [SH, "-c", 'for n in "$@"; do "$0" "$n" || exit 1; echo; done', BG] + N5,
          composition=True, provenance="audit fix, unverified", notes="no multi-value read: five calls from one /bin/sh, SAME construction on both machines", **bcom)
    g.add("secrets-bash", "secrets-bash", "soft", "miss", [BG, MISS], provenance="new, unverified", notes="bash script", **bcom)
    g.add("secrets-bash", "secrets-bash", "soft", "run1", [BR, "--no-mask", N1, "--"] + child([N1]), provenance="round-1 argv", notes="secrets-run --no-mask", **bcom)
    g.add("secrets-bash", "secrets-bash", "soft", "run5", [BR, "--no-mask"] + N5 + ["--"] + child(N5), provenance="new, unverified", notes="secrets-run --no-mask, five names", **bcom)
    g.add("secrets-bash", "secrets-bash", "soft", "run1-masked", [BR, "--mask", N1, "--"] + child([N1], raw=True), mark=r"\[secret:BENCH_TOKEN_01\]",
          provenance="round-1 argv", notes="secrets-run --mask (perl filter)", **bcom)
    if mac:
        g.add("secrets-bash", "secrets-bash", "keychain-cache", "get1", [BG, N1],
              env={**benv, "SECRETS_BACKEND": "keychain", "SECRETS_KEYCHAIN": KCF}, version="2.0.0", artifact=BG,
              key="OS keychain", resident="none", author=True, mode="default backend, keychain path overridden to a throwaway keychain file",
              provenance="new, unverified", notes="the owner's macOS default (keychain cache) on a throwaway keychain file never added to the search list; "
                                                  "the cache is filled by the setup step the way `secrets load` writes it (security -i, hex, account = id -un), "
                                                  "`secrets load` itself is never run (rule 1)")

    # ---------------------------------------------------------------- age and rage baselines (no named read: dump only)
    g.entrant("age", "age", [
        {"argv": [SH, "-c", f"mkdir -p {{entrant}}/keys {{entrant}}/soft {{entrant}}/wrong && {AGEKG} -o {{entrant}}/keys/soft.key 2>/dev/null && "
                            f"{AGE} -e -i {{entrant}}/keys/soft.key -o {{entrant}}/soft/all.env.age"], "stdin": "fixture:main"},
        {"argv": [SH, "-c", f"{AGEKG} -o {{tmp}}/o.key 2>/dev/null && {AGE} -e -i {{tmp}}/o.key -o {{entrant}}/wrong/all.env.age && /usr/bin/find {{tmp}}/o.key -delete"], "stdin": "fixture:main"},
        {"argv": [SH, "-c", f"{AGEKG} -o {{tmp}}/pw.key 2>/dev/null && {AGE}-keygen -y {{tmp}}/pw.key > {{entrant}}/keys/pw.pub && "
                            f"{AGE} -e -j batchpass -o {{entrant}}/keys/pw.key.age < {{tmp}}/pw.key && /usr/bin/find {{tmp}}/pw.key -delete"],
         "env": {"AGE_PASSPHRASE": DUMMY_PASS, "PATH": AGEDIR + ":/usr/bin:/bin"}, "stdin": "", "label": "pwkey"},
        {"argv": [SH, "-c", f"{AGE} -e -R {{entrant}}/keys/pw.pub -o {{entrant}}/pw.env.age"], "stdin": "fixture:main", "label": "pwkey"},
    ] + ([{"argv": [SH, "-c", "/opt/homebrew/bin/age-plugin-se keygen --access-control none --recipient-type tag -o {entrant}/keys/se.key >/dev/null 2>&1 && "
                              f"{AGE} -e -i {{entrant}}/keys/se.key -o {{entrant}}/se.env.age"],
          "env": {"PATH": "/opt/homebrew/bin:/usr/bin:/bin"}, "stdin": "fixture:main", "label": "se"}] if mac else []))
    aenv = {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": ("/opt/homebrew/bin:" if mac else "/opt/tools/bin:") + "/usr/bin:/bin"}
    acom = dict(version=AGEV, artifact=AGE, resident="none", env=aenv, provenance="self-tested")
    g.add("age", "age", "soft", "dump", [AGE, "-d", "-i", "{entrant}/keys/soft.key", "{entrant}/soft/all.env.age"], key="plaintext file",
          notes="BASELINE: whole 51-value file to stdout, the honest plain-age number to print beside ours", **acom)
    g.add("age", "age", "soft", "wrongkey", [AGE, "-d", "-i", "{entrant}/keys/soft.key", "{entrant}/wrong/all.env.age"], key="plaintext file",
          notes="file encrypted to another key", **acom)
    g.add("age", "age", "soft-sed", "get1", [SH, "-c", f"{AGE} -d -i {{entrant}}/keys/soft.key {{entrant}}/soft/all.env.age | /usr/bin/sed -n 's/^{N1}=//p'"],
          key="plaintext file", composition=True, notes="COMPOSITION: age piped to sed inside /bin/sh; compare with the sh floor; never ranked as get1", **acom)
    g.add("age", "age", "pwkey", "dump", [SH, "-c", f"{AGE} -d -j batchpass {{entrant}}/keys/pw.key.age | {AGE} -d -i - {{entrant}}/pw.env.age"],
          key="passphrase-wrapped", composition=True, mode="non-default: identity wrapped with age-plugin-batchpass (AGE_PASSPHRASE), scrypt work factor 18",
          notes="EQUAL-PROTECTION row: the identity is unwrapped with scrypt on every call",
          **{**acom, "env": {**aenv, "AGE_PASSPHRASE": DUMMY_PASS, **({} if mac else {"PATH": AGEDIR + ":" + aenv["PATH"]})}})
    if mac:
        g.add("age", "age", "se-tag", "dump", [AGE, "-d", "-i", "{entrant}/keys/se.key", "{entrant}/se.env.age"], key="Secure Enclave no prompt",
              notes="tag recipient written by age 1.3.2; age spawns age-plugin-se 0.2.1", **acom)

    # ---------------------------------------------------------------- rage baseline (store written by age, read by rage)
    RAGE = "{tools}/rage/rage" if mac else "/opt/tools/bin/rage"
    g.entrant("rage", "rage", [
        {"argv": [SH, "-c", T(SOFTKEY + " && mkdir -p {entrant}/soft && <AGE> -e -i {entrant}/keys/soft.key -o {entrant}/soft/all.env.age", AGE=AGE)],
         "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}, "stdin": "fixture:main"}])
    g.add("rage", "rage", "soft", "dump", [RAGE, "-d", "-i", "{entrant}/keys/soft.key", "{entrant}/soft/all.env.age"], version="0.13.0",
          artifact=RAGE, key="plaintext file", resident="none", env=aenv, provenance="round-1 argv", notes="BASELINE: rage whole-file decrypt")

    # ---------------------------------------------------------------- fnox (same flags on both machines; audit fixes)
    FN = "{tools}/fnox/fnox" if mac else "/opt/tools/bin/fnox"
    FHDR = "default_provider = \"age\"\\n\\n[providers.age]\\ntype = \"age\"\\nrecipients = [\"%s\"]\\n"

    def fnox_store(d, keyvar="$pub", stdin="fixture:main", extra=""):
        return {"argv": [SH, "-c", T(SOFTKEY + " && mkdir -p {entrant}/<D> && cd {entrant}/<D> && "
                                     "{ [ -f fnox.toml ] || printf '<H>' \"<KV>\" > fnox.toml; } && <FN> import -p age --force env >/dev/null",
                                     D=d, H=FHDR, KV=keyvar, FN=FN)],
                "env": {"FNOX_AGE_KEY_FILE": "{entrant}/keys/soft.key", "FNOX_DAEMON": "off", "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB},
                "stdin": stdin}
    fsetup = [fnox_store("soft"), fnox_store("s500", stdin="fixture:s500"), fnox_store("s5000", stdin="fixture:s5000")]
    # 5 scopes in one fnox.toml: scopes 1,3,5 encrypted to this machine's key (provider age), scopes 2 and 4 to a key
    # this machine does not keep (provider age_foreign, its identity deleted right after its public key is read)
    fsetup.append({"argv": [SH, "-c", T("mkdir -p {entrant}/scope5 && cd {entrant}/scope5 && <KG> -o {tmp}/foreign.key 2>/dev/null && "
                                        "fpub=$(<AY> -y {tmp}/foreign.key) && /usr/bin/find {tmp}/foreign.key -delete && pub=$(<AY> -y {entrant}/keys/soft.key) && "
                                        "printf '<H>\\n[providers.age_foreign]\\ntype = \"age\"\\nrecipients = [\"%s\"]\\n' \"$pub\" \"$fpub\" > fnox.toml",
                                        KG=AGEKG, AY=AGEY, H=FHDR)],
                   "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}, "stdin": ""})
    for k in range(1, 6):
        fsetup.append({"argv": [SH, "-c", T("cd {entrant}/scope5 && <FN> import -p <P> --force env >/dev/null", FN=FN, P="age_foreign" if k in (2, 4) else "age")],
                       "env": {"FNOX_AGE_KEY_FILE": "{entrant}/keys/soft.key", "FNOX_DAEMON": "off", "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB},
                       "stdin": f"fixture:scope5-{k}"})
    if mac:
        # fnox 1.50.0 cannot ENCRYPT to an age1tag1 recipient (it looks for age-plugin-tag) but decrypts one. So each
        # value is an age 1.3.2 ciphertext to the tag recipient (binary, base64), written into fnox.toml by hand.
        fsetup.append({"argv": [SH, "-c", T("mkdir -p {entrant}/se-tag && " + SEGEN + " && cd {entrant}/se-tag && { printf '<H>\\n[secrets]\\n' \"$sepub\"; "
                                            "while IFS='=' read -r k v; do ct=$(printf '%s' \"$v\" | <AGE> -r \"$sepub\" | /usr/bin/base64 | /usr/bin/tr -d '\\n') || exit 1; "
                                            "printf '%s = { provider = \"age\", value = \"%s\" }\\n' \"$k\" \"$ct\"; done; } > fnox.toml",
                                            H=FHDR, AGE=AGE)],
                       "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}, "stdin": "fixture:main", "label": "se"})
    # FNOX_DAEMON=on rows start a per-key daemon on demand, which detaches from the spawner's process group; this
    # supervisor stops it (fnox finds its daemon only with the same key setting and config dir).
    fstop = "; ".join(T("cd {entrant}/<D> && FNOX_DAEMON=on FNOX_AGE_KEY_FILE={entrant}/keys/<K> <FN> daemon stop >/dev/null 2>&1", D=d, K=k, FN=FN)
                      for d, k in (("soft", "soft.key"),) + ((("se-tag", "se.key"),) if mac else ()))
    g.entrant("fnox", "fnox", fsetup, daemons=[{"argv": [SH, "-c", idle_supervisor(":", fstop)],
                                                "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}}])
    fcfgs = [("soft", "plaintext file", "{entrant}/keys/soft.key", "age provider, X25519 key file", UB)]
    if mac:
        fcfgs.append(("se-tag", "Secure Enclave no prompt", "{entrant}/keys/se.key",
                      "age provider, Secure Enclave TAG key; fnox.toml values are age 1.3.2 ciphertexts to the age1tag1 recipient (fnox cannot write them itself; it decrypts them)",
                      "/opt/homebrew/bin:" + UB))  # fnox runs age-plugin-se 0.2.1 from PATH for the tag identity
    for cfg, kar, keyf, how, fpath in fcfgs:
        for dm, denv, res, mode in (("", {"FNOX_DAEMON": "off"}, "none", "default (daemon off)"),
                                    ("-daemon", {"FNOX_DAEMON": "on"}, "daemon", "non-default: FNOX_DAEMON=on")):
            e = {"FNOX_AGE_KEY_FILE": keyf, "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": fpath, **denv}
            cwd = f"{{entrant}}/{cfg}"
            fc = dict(version="1.50.0", artifact=FN, key=kar, resident=res, mode=mode, env=e, cwd=cwd)
            nb = f"fnox.toml with 51 values, each its own age ciphertext; {how}"
            g.add("fnox", "fnox", cfg + dm, "get1", [FN, "get", N1], provenance="round-1 argv", notes=nb, **fc)
            g.add("fnox", "fnox", cfg + dm, "get5", [FN, "export"] + N5, provenance="audit fix, unverified",
                  notes=nb + "; export with five names (only those are resolved), both machines", **fc)
            g.add("fnox", "fnox", cfg + dm, "dump", [FN, "export"], provenance="round-1 argv", notes=nb + "; export, all values", **fc)
            g.add("fnox", "fnox", cfg + dm, "get1big", [FN, "get", BIG], provenance="round-1 argv", notes=nb, **fc)
            g.add("fnox", "fnox", cfg + dm, "miss", [FN, "get", MISS], provenance="new, unverified", notes=nb, **fc)
            g.add("fnox", "fnox", cfg + dm, "run1", [FN, "exec", "--only", N1, "--"] + child([N1]), provenance="audit fix, unverified",
                  notes=nb + "; exec --only NAME on BOTH machines", **fc)
            g.add("fnox", "fnox", cfg + dm, "run5", [FN, "exec"] + sum([["--only", n] for n in N5], []) + ["--"] + child(N5),
                  provenance="new, unverified", notes=nb + "; exec with --only per name (repeatable flag assumed; verify with --help)", **fc)
            g.add("fnox", "fnox", cfg + dm, "run1-masked", [FN, "exec", "--redact", "--only", N1, "--"] + child([N1], raw=True), mark=r"\[REDACTED\]",
                  provenance="round-1 argv", notes=nb + "; exec --redact --only NAME", **fc)
            g.add("fnox", "fnox", cfg + dm, "par20", [FN, "get", N1], provenance="new, unverified", notes=nb + "; 20 concurrent gets", **fc)
            pre = [["/usr/bin/find", "{home}/.cache", "-mindepth", "1", "-delete"]]
            if dm:
                pre.insert(0, [FN, "daemon", "stop"])
            g.add("fnox", "fnox", cfg + dm, "cold", [FN, "get", N1], pre=pre, provenance="new, unverified",
                  notes=nb + "; before each sample: daemon stopped (daemon rows) and caches under HOME deleted, untimed. "
                             "Cold rows should get their own config dir and daemon instance so warm rows stay warm: TODO in setup", **fc)
        if cfg == "soft":
            for shape, (fx, name) in SHAPES.items():
                g.add("fnox", "fnox", "soft", "get1", [FN, "get", name], names=[name], fixture=fx, shape=shape, version="1.50.0", artifact=FN,
                      key=kar, resident="none", env={"FNOX_AGE_KEY_FILE": keyf, "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB, "FNOX_DAEMON": "off"},
                      cwd=f"{{entrant}}/{fx}", provenance="new, unverified",
                      notes=f"scale shape {shape}" + ("; one fnox.toml with 100 values, scopes 2 and 4 under a second age provider whose key this machine "
                                                      "does not keep" if shape == "scope5" else ""))
    if not mac:
        FL = "/opt/tools/bin/fnox-lite"
        e = {"FNOX_AGE_KEY_FILE": "{entrant}/keys/soft.key", "FNOX_DAEMON": "off", "HOME": "{home}", "PATH": UB}
        g.entrant("fnox-lite", "fnox-lite", [fnox_store("soft")])  # store written by full fnox (same format)
        g.add("fnox-lite", "fnox-lite", "soft", "get1", [FL, "get", N1], version="1.50.0", artifact=FL, key="plaintext file", resident="none",
              env=e, cwd="{entrant}/soft", provenance="round-1 argv", notes="fnox-lite release build; fnox.toml written by fnox import")
        g.add("fnox-lite", "fnox-lite", "soft", "run1", [FL, "exec", "--only", N1, "--"] + child([N1]), version="1.50.0", artifact=FL,
              key="plaintext file", resident="none", env=e, cwd="{entrant}/soft", provenance="audit fix, unverified", notes="exec --only NAME")

    # ---------------------------------------------------------------- sops (+ tag-key rows on the Mac)
    SOPS = "{tools}/sops/sops" if mac else "/opt/tools/bin/sops"
    SENC = SOPS + " encrypt --age \"$R\" --input-type dotenv --output-type dotenv /dev/stdin"
    senv = {"SOPS_DISABLE_VERSION_CHECK": "1", "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}
    # run1: `sops exec-env` has no name filter and injects every value in the file. So that sops hands the child ONE
    # secret, as every other run1 row does, its run1 file holds only the requested value (labeled non-default).
    ONE = f"/usr/bin/grep '^{N1}='"
    ssetup = [{"argv": [SH, "-c", T(SOFTKEY + " && R=$pub && <ENC> > {entrant}/soft.enc.env", ENC=SENC)], "env": senv, "stdin": "fixture:main"},
              {"argv": [SH, "-c", T("R=$(<AY> -y {entrant}/keys/soft.key) && <ONE> | <ENC> > {entrant}/soft.run1.enc.env", AY=AGEY, ONE=ONE, ENC=SENC)],
               "env": senv, "stdin": "fixture:main"}]
    if mac:
        # sops 3.13.3 cannot encrypt to age1tag1 (it looks for age-plugin-tag) but decrypts it. So the file is written to a
        # temporary X25519 key, then its data key is re-wrapped to the tag recipient by the age 1.3.2 CLI (pipes only),
        # and the temporary key is deleted. Same construction as round-1 probe 33, which sops decrypted.
        rewrap = ("<KG> -o {tmp}/sops-tmp.key 2>/dev/null && R=$(<AY> -y {tmp}/sops-tmp.key) && <SRC> | <ENC> > {tmp}/sops-tmp.env && "
                  "enc=$(/usr/bin/sed -n 's/^sops_age__list_0__map_enc=//p' {tmp}/sops-tmp.env | /usr/bin/awk '{gsub(/\\\\n/, \"\\n\"); printf \"%s\", $0}' "
                  "| <AGE> -d -i {tmp}/sops-tmp.key | <AGE> -a -r \"$sepub\" | /usr/bin/awk '{printf \"%s\\\\n\", $0}') && [ -n \"$enc\" ] && "
                  "ENC=\"$enc\" RCP=\"$sepub\" /usr/bin/awk 'index($0, \"sops_age__list_0__map_enc=\") == 1 {print \"sops_age__list_0__map_enc=\" ENVIRON[\"ENC\"]; next} "
                  "index($0, \"sops_age__list_0__map_recipient=\") == 1 {print \"sops_age__list_0__map_recipient=\" ENVIRON[\"RCP\"]; next} {print}' {tmp}/sops-tmp.env > <OUT> && "
                  "/usr/bin/find {tmp}/sops-tmp.key {tmp}/sops-tmp.env -delete")
        ssetup.append({"argv": [SH, "-c", T(SEGEN + " && " + rewrap, KG=AGEKG, AY=AGEY, SRC="/bin/cat", ENC=SENC, AGE=AGE, OUT="{entrant}/se-tag.enc.env")],
                       "env": senv, "stdin": "fixture:main", "label": "se"})
        ssetup.append({"argv": [SH, "-c", T("sepub=$(/usr/bin/sed -n 's/^# public key: //p' {entrant}/keys/se.key | /usr/bin/head -1) && " + rewrap,
                                            KG=AGEKG, AY=AGEY, SRC=ONE, ENC=SENC, AGE=AGE, OUT="{entrant}/se-tag.run1.enc.env")],
                       "env": senv, "stdin": "fixture:main", "label": "se"})
    g.entrant("sops", "sops", ssetup)
    scfgs = [("soft", "plaintext file", "{entrant}/keys/soft.key")]
    if mac:
        scfgs.append(("se-tag", "Secure Enclave no prompt", "{entrant}/keys/se.key"))
    for cfg, kar, keyf in scfgs:
        e = {"SOPS_AGE_KEY_FILE": keyf, "SOPS_DISABLE_VERSION_CHECK": "1", "HOME": "{home}", "PATH": TP + UB}
        f = f"{{entrant}}/{cfg}.enc.env"
        sc = dict(version="3.13.3", artifact=SOPS, key=kar, resident="none", env=e)
        prov = "round-1 argv" if cfg == "soft" else "audit fix, unverified"
        g.add("sops", "sops", cfg, "get1", [SOPS, "decrypt", "--extract", f'["{N1}"]', f], provenance=prov, notes="decrypt --extract", **sc)
        g.add("sops", "sops", cfg, "get1big", [SOPS, "decrypt", "--extract", f'["{BIG}"]', f], provenance=prov, notes="decrypt --extract", **sc)
        g.add("sops", "sops", cfg, "dump", [SOPS, "decrypt", f], provenance=prov, notes="whole file (was mislabeled get5 in round 1)", **sc)
        g.add("sops", "sops", cfg, "run1", [SOPS, "exec-env", f"{{entrant}}/{cfg}.run1.enc.env", "{child} {nonce} " + N1], provenance="audit fix, unverified",
              **{**sc, "mode": "non-default store layout: a file holding only the requested value (exec-env has no name filter)"},
              notes="exec-env runs the command through a shell and injects EVERY value of the file, so the run1 file holds one value; "
                    "on the 51-value file the child would receive all 51 (over-injection)")
        g.add("sops", "sops", cfg, "miss", [SOPS, "decrypt", "--extract", f'["{MISS}"]', f], provenance="new, unverified", notes="", **sc)

    # ---------------------------------------------------------------- gopass (age backend, agent)
    GP = "{tools}/gopass/gopass" if mac else "/opt/tools/bin/gopass"
    GPCFG = ("for kv in core.autosync=false core.autoimport=false core.autopush=false core.notifications=false core.exportkeys=false "
             "core.cliptimeout=1 show.safecontent=false updater.check=false <EXTRA>; do <GP> config \"${kv%%=*}\" \"${kv#*=}\" >/dev/null 2>&1 || exit 1; done")

    def gp_store(home, extra):
        return {"argv": [SH, "-c", T("mkdir -p <H> && <GP> --yes setup --crypto age --storage fs --name bench --email bench@example.invalid "
                                     ">/dev/null 2>&1 </dev/null && " + GPCFG + " && while IFS='=' read -r k v; do printf '%s\\n' \"$v\" | "
                                     "<GP> insert -f \"$k\" >/dev/null 2>&1 || exit 1; done; rc=$?; "
                                     "<GP> age agent stop >/dev/null 2>&1; exit $rc", H=home, GP=GP, EXTRA=extra)],  # inserts auto-start the agent
                "env": {"GOPASS_HOMEDIR": home, "GOPASS_AGE_PASSWORD": DUMMY_PASS, "GOPASS_NO_NOTIFY": "true", "GOPASS_NO_REMINDER": "true",
                        "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB}, "stdin": "fixture:main"}
    gpd_env = {"GOPASS_HOMEDIR": "{entrant}/gp", "GOPASS_AGE_PASSWORD": DUMMY_PASS, "GOPASS_NO_NOTIFY": "true", "GOPASS_NO_REMINDER": "true",
               "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB}
    gp_start = T("<GP> age agent start >/dev/null 2>&1 </dev/null & i=0; until <GP> age agent status >/dev/null 2>&1; do i=$((i+1)); "
                 "[ $i -gt 100 ] && break; /bin/sleep 0.1; done; <GP> age agent unlock >/dev/null 2>&1", GP=GP)
    g.entrant("gopass", "gopass", [gp_store("{entrant}/gp", "age.agent-enabled=true"), gp_store("{entrant}/gp-noagent", "")],
              daemons=[{"argv": [SH, "-c", idle_supervisor(gp_start, T("<GP> age agent stop >/dev/null 2>&1", GP=GP), "{entrant}/gp-agent.ready")],
                        "env": gpd_env, "ready": ["/bin/test", "-f", "{entrant}/gp-agent.ready"]}])
    ge = {"GOPASS_HOMEDIR": "{entrant}/gp", "GOPASS_NO_NOTIFY": "true", "GOPASS_NO_REMINDER": "true", "HOME": "{home}", "PATH": UB}
    gc = dict(version="1.17.5", artifact=GP, key="passphrase-wrapped", resident="agent", env=ge, mode="non-default: age agent enabled and unlocked")
    g.add("gopass", "gopass", "age-agent", "get1", [GP, "show", "-o", N1], provenance="round-1 argv", notes="identity scrypt-wrapped, held unwrapped by the agent", **gc)
    g.add("gopass", "gopass", "age-agent", "get1big", [GP, "show", "-o", BIG], provenance="round-1 argv", notes="", **gc)
    g.add("gopass", "gopass", "age-agent", "get5", [SH, "-c", 'for n in "$@"; do "$0" show -o "$n" || exit 1; echo; done', GP] + N5, composition=True,
          provenance="round-1 argv", notes="five calls from one /bin/sh (no multi-value read)", **gc)
    g.add("gopass", "gopass", "age-agent", "run1", [GP, "env", N1, "--"] + child([N1]), provenance="round-1 argv", notes="gopass env", **gc)
    g.add("gopass", "gopass", "age-agent", "miss", [GP, "show", "-o", MISS], provenance="new, unverified", notes="", **gc)
    g.add("gopass", "gopass", "age-noagent", "get1", [GP, "show", "-o", N1], version="1.17.5", artifact=GP, key="passphrase-wrapped", resident="none",
          env={**ge, "GOPASS_HOMEDIR": "{entrant}/gp-noagent", "GOPASS_AGE_PASSWORD": DUMMY_PASS}, provenance="round-1 argv",
          notes="gopass default (no agent): scrypt unwrap of the identity on every call")

    # ---------------------------------------------------------------- pass, passage (one file per secret)
    INS = ("while IFS='=' read -r k v; do printf '%s\\n' \"$v\" | <TOOL> insert -m -f \"$k\" >/dev/null 2>&1 || exit 1; done")
    PG = "{tools}/passage/passage" if mac else "/opt/tools/bin/passage"
    pe = {"PASSAGE_DIR": "{entrant}/store", "PASSAGE_IDENTITIES_FILE": "{entrant}/keys/soft.key", "HOME": "{home}",
          "PATH": ("{tools}/passage/getopt-bin:/opt/homebrew/bin:" if mac else "/opt/tools/bin:") + UB}
    g.entrant("passage", "passage", [{"argv": [SH, "-c", T(SOFTKEY + " && mkdir -p {entrant}/store && printf '%s\\n' \"$pub\" > {entrant}/store/.age-recipients && " + INS,
                                                          TOOL=PG)], "env": {**pe, "TMPDIR": "{tmp}"}, "stdin": "fixture:main"}])
    pc = dict(version="1.7.4a0", artifact=PG, key="plaintext file", resident="none", env=pe,
              mode="patched GETOPT path (diff published)" if mac else "default")
    g.add("passage", "passage", "soft", "get1", [PG, "show", N1], provenance="round-1 argv", notes="bash script over age, one file per secret", **pc)
    g.add("passage", "passage", "soft", "get5", [SH, "-c", 'for n in "$@"; do "$0" show "$n" || exit 1; echo; done', PG] + N5, composition=True,
          provenance="round-1 argv", notes="five calls from one /bin/sh", **pc)
    g.add("passage", "passage", "soft", "miss", [PG, "show", MISS], provenance="new, unverified", notes="", **pc)
    PA = "{tools}/pass/pass" if mac else "/usr/bin/pass"
    pae = {"GNUPGHOME": "{entrant}/gnupg", "PASSWORD_STORE_DIR": "{entrant}/store", "HOME": "{home}",
           "PATH": "{tools}/pass/getopt-bin:/opt/homebrew/bin:" + UB if mac else UB}
    GPGKEY = ("mkdir -p {entrant}/gnupg && chmod 700 {entrant}/gnupg && printf '%%no-protection\\nKey-Type: EDDSA\\nKey-Curve: ed25519\\nSubkey-Type: ECDH\\n"
              "Subkey-Curve: cv25519\\nName-Real: bench\\nName-Email: bench@example.invalid\\nExpire-Date: 0\\n%%commit\\n' | gpg --batch --quiet --generate-key "
              ">/dev/null 2>&1 && fpr=$(gpg --batch --list-keys --with-colons | /usr/bin/awk -F: '/^fpr/{print $10; exit}') && [ -n \"$fpr\" ] && "
              "echo \"$fpr:6:\" | gpg --batch --import-ownertrust >/dev/null 2>&1 && <PA> init \"$fpr\" >/dev/null")
    g.entrant("pass", "pass", [
        {"argv": [SH, "-c", T(GPGKEY, PA=PA) + "; rc=$?; gpgconf --kill all; exit $rc"], "env": {**pae, "TMPDIR": "{tmp}"}, "stdin": ""},
        {"argv": [SH, "-c", T(INS, TOOL=PA) + "; rc=$?; gpgconf --kill all; exit $rc"], "env": {**pae, "TMPDIR": "{tmp}"}, "stdin": "fixture:main"}],
        daemons=[{"argv": [SH, "-c", idle_supervisor("gpgconf --launch gpg-agent", "gpgconf --kill all")], "env": pae}])
    pac = dict(version="1.7.4", artifact=PA, key="plaintext file", resident="agent", env=pae,
               mode="gpg key without passphrase (bench choice)" + ("; patched GETOPT path (diff published)" if mac else ""))
    g.add("pass", "pass", "gpg", "get1", [PA, "show", N1], provenance="round-1 argv", notes="", **pac)
    g.add("pass", "pass", "gpg", "get5", [SH, "-c", 'for n in "$@"; do "$0" show "$n" || exit 1; echo; done', PA] + N5, composition=True,
          provenance="round-1 argv", notes="five calls from one /bin/sh", **pac)
    g.add("pass", "pass", "gpg", "cold", [PA, "show", N1], pre=[["/bin/sh", "-c", "gpgconf --kill gpg-agent"]], provenance="new, unverified",
          notes="gpg-agent killed untimed before each sample", **pac)

    # ---------------------------------------------------------------- dotenvx (identical flags on both machines)
    DX = "{tools}/dotenvx/dotenvx" if mac else "/opt/tools/bin/dotenvx"
    NO = ["--no-armor", "--no-native", "--no-1password", "--no-bitwarden"]
    de = {"HOME": "{home}", "PATH": UB}
    # v0.3 fix: `dotenvx run` has no name filter and injects every value of its file, so the run rows read a second
    # file holding only the requested value (same construction as the sops run1 rows), in its own dir with its own key.
    g.entrant("dotenvx", "dotenvx", [{"argv": [SH, "-c", T("cd {entrant} && /bin/cat > .env && <DX> encrypt -f .env <NO> >/dev/null 2>&1", DX=DX, NO=" ".join(NO))],
                                      "env": {**de, "TMPDIR": "{tmp}"}, "stdin": "fixture:main"},
                                     {"argv": [SH, "-c", T("mkdir -p {entrant}/run1 && cd {entrant}/run1 && <ONE> > .env && <DX> encrypt -f .env <NO> >/dev/null 2>&1",
                                                           ONE=f"/usr/bin/grep '^{N1}='", DX=DX, NO=" ".join(NO))],
                                      "env": {**de, "TMPDIR": "{tmp}"}, "stdin": "fixture:main", "label": "run1"}])
    dc = dict(version="2.38.2", artifact=DX, key="plaintext file", resident="none", env=de, cwd="{entrant}",
              mode="non-default: " + " ".join(NO) + " (the default tries the OS secret store)")
    g.add("dotenvx", "dotenvx", "file", "get1", [DX, "get", N1, "-f", ".env"] + NO, provenance="audit fix, unverified", notes="SAME flags on both machines", **dc)
    g.add("dotenvx", "dotenvx", "file", "dump", [DX, "get", "-f", ".env"] + NO, provenance="audit fix, unverified", notes="get with no key: all values (JSON)", **dc)
    d1 = {**dc, "cwd": "{entrant}/run1",
          "mode": dc["mode"] + "; non-default store layout: a file holding only the requested value (run has no name filter)"}
    g.add("dotenvx", "dotenvx", "file", "run1", [DX, "run", "-f", ".env"] + NO + ["--"] + child([N1]), provenance="v0.3 fix, unverified",
          notes="run has no name filter and injects every value of its file, so the run rows work in {entrant}/run1, whose .env (own key in its "
                "own .env.keys) holds one value; argv unchanged; on the 51-value file the child would receive all 51 (over-injection)", **d1)
    g.add("dotenvx", "dotenvx", "file", "run1-masked", [DX, "run", "-f", ".env"] + NO + ["--redact", "--"] + child([N1], raw=True), mark=r"\[REDACTED\]",
          provenance="v0.3 fix, unverified", notes="one-value file as run1; --redact (the v0.2 note expected the child's environment to be redacted; the v0.3 M5 pilot saw the "
                "child get the real value and the [REDACTED] mark on stdout and stderr, 5/5)", **d1)
    if mac:
        # Homebrew node is used in place (its libnode is loaded by rpath, so a copied binary would not start); the npm
        # package is staged. node is not in the Linux bench image, so this row is Mac-only (see skipped).
        g.add("dotenvx", "dotenvx", "npm-node", "get1", ["/opt/homebrew/bin/node", "{tools}/dotenvx-npm/node_modules/@dotenvx/dotenvx/src/cli/dotenvx.js", "get", N1, "-f", ".env"] + NO,
              version="2.38.2 (npm) under Homebrew node (unpinned; version recorded at staging)", artifact="/opt/homebrew/bin/node", key="plaintext file",
              resident="none", env=de, cwd="{entrant}", mode="non-default: npm package under node, same flags", provenance="new, unverified",
              notes="audit asked for the npm-under-node row")

    # ---------------------------------------------------------------- secretspec
    SS = "{tools}/secretspec/secretspec" if mac else "/opt/tools/bin/secretspec"
    sse = {"SECRETSPEC_REASON": "benchmark on dummy data", "SOPS_AGE_KEY_FILE": "{entrant}/keys/soft.key", "HOME": "{home}",
           "PATH": ("{tools}/sops:" if mac else "/opt/tools/bin:") + UB}
    g.entrant("secretspec", "secretspec", [{"argv": [SH, "-c", T(
        SOFTKEY + " && cd {entrant} && /usr/bin/tee plain.env | <SOPS> encrypt --age \"$pub\" --input-type dotenv --output-type yaml /dev/stdin > soft.enc.yaml && "
        "{ printf '[project]\\nname = \"bench\"\\nrevision = \"1.0\"\\n\\n[profiles.default]\\n'; /usr/bin/cut -d= -f1 plain.env | "
        "while read -r n; do printf '%s = { description = \"dummy\", required = true }\\n' \"$n\"; done; "
        "printf '\\n[scopes.run1]\\nsecrets = [\"<N1>\"]\\n'; } > secretspec.toml", SOPS=SOPS, N1=N1)],
        "env": {"SOPS_DISABLE_VERSION_CHECK": "1", "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}, "stdin": "fixture:main"}])
    sp = "sops://{entrant}/soft.enc.yaml"
    ssc = dict(version="0.21.1", artifact=SS, key="plaintext file", resident="none", env=sse, cwd="{entrant}",
               mode="non-default: sops provider (keyring default is the login keychain)")
    g.add("secretspec", "secretspec", "sops", "get1", [SS, "get", N1, "-p", sp], provenance="round-1 argv", notes="spawns sops", **ssc)
    g.add("secretspec", "secretspec", "sops", "dump", [SS, "export", "-p", sp, "--format", "dotenv"], provenance="round-1 argv", notes="", **ssc)
    g.add("secretspec", "secretspec", "sops", "run1", [SS, "run", "--scope", "run1", "-p", sp, "--"] + child([N1]), provenance="v0.3 fix, unverified",
          notes="v0.3 fix: --scope run1, the tool's documented name filter (0.17+; [scopes.run1] in secretspec.toml lists only the requested name); "
                "without it run injects every declared secret",
          **{**ssc, "mode": ssc["mode"] + "; --scope run1 ([scopes.run1] in secretspec.toml names only the requested value)"})
    g.add("secretspec", "secretspec", "dotenv-plaintext", "get1", [SS, "get", N1, "-p", "dotenv://{entrant}/plain.env"], store_encrypted=False,
          **{**ssc, "mode": "non-default: dotenv provider, PLAINTEXT store"}, provenance="round-1 argv", notes="no encryption at all: plaintext label on both machines")

    # ---------------------------------------------------------------- varlock (filter + forced file backend on both machines)
    VL = "{tools}/varlock/varlock" if mac else "/opt/tools/bin/varlock"
    ve = {"_VARLOCK_FORCE_FILE_ENCRYPTION_FALLBACK": "1", "VARLOCK_TELEMETRY_DISABLED": "1", "DO_NOT_TRACK": "1", "HOME": "{home}", "PATH": UB}
    g.entrant("varlock", "varlock", [
        {"argv": [SH, "-c", T("cd {entrant} && <VL> telemetry disable >/dev/null 2>&1; exit 0", VL=VL)], "env": {**ve, "TMPDIR": "{tmp}"}, "stdin": ""},
        {"argv": [SH, "-c", T("cd {entrant} && printf '# @defaultSensitive=true @defaultRequired=false\\n# ---\\n' > .env.schema && : > .env.local && "
                              "while IFS='=' read -r k v; do printf '%s=\\n' \"$k\" >> .env.schema; "
                              "ref=$(printf '%s' \"$v\" | <VL> encrypt 2>/dev/null | /usr/bin/grep -o 'varlock(\"local:[^\"]*\")' | /usr/bin/head -1); "
                              "[ -n \"$ref\" ] || exit 1; printf '%s=%s\\n' \"$k\" \"$ref\" >> .env.local; done", VL=VL)],
         "env": {**ve, "TMPDIR": "{tmp}"}, "stdin": "fixture:main"}])
    vc = dict(version="1.25.0", artifact=VL, key="plaintext file", resident="none", env=ve, cwd="{entrant}",
              mode="non-default: _VARLOCK_FORCE_FILE_ENCRYPTION_FALLBACK=1 (undocumented internal variable; default on macOS is the Secure Enclave helper)")
    g.add("varlock", "varlock", "file", "get1", [VL, "printenv", N1], provenance="round-1 argv", notes="", **vc)
    g.add("varlock", "varlock", "file", "dump", [VL, "load", "--format", "env"], provenance="round-1 argv", notes="", **vc)
    g.add("varlock", "varlock", "file", "run1", [VL, "run", "--no-redact-stdout", "--filter", N1, "--"] + child([N1]), provenance="audit fix, unverified",
          notes="--filter NAME on BOTH machines", **vc)
    g.add("varlock", "varlock", "file", "run1-masked", [VL, "run", "--filter", N1, "--"] + child([N1], raw=True), mark=VARLOCK_MARK,
          provenance="audit fix, unverified", notes="default redaction; " + VARLOCK_MARK_NOTE, **vc)

    # ---------------------------------------------------------------- psst
    BUN = "{tools}/bun/bun" if mac else "/opt/tools/bin/bun"
    PSTS = "{tools}/psst/node_modules/psst-cli/src/main.ts" if mac else "/opt/tools/bun/install/global/node_modules/psst-cli/src/main.ts"
    # PATH holds only bun's directory: psst's init otherwise calls /usr/bin/security against the login keychain
    pse = {"PSST_PASSWORD": DUMMY_PASS, "HOME": "{home}", "PATH": "{tools}/bun" if mac else "/opt/tools/bin"}
    PS = [BUN, PSTS]
    g.entrant("psst", "psst", [{"argv": PS + ["init"], "env": {**pse, "TMPDIR": "{tmp}"}, "cwd": "{entrant}", "stdin": ""},
                               {"argv": PS + ["import", "/dev/stdin"], "env": {**pse, "TMPDIR": "{tmp}"}, "cwd": "{entrant}", "stdin": "fixture:main"}])
    psc = dict(version="0.7.1", artifact=BUN, key="passphrase-wrapped", resident="none", env=pse, cwd="{entrant}",
               mode="non-default: PSST_PASSWORD (default keeps the key in the login keychain)")
    g.add("psst", "psst", "password", "get1", PS + ["get", N1], provenance="round-1 argv", notes="", **psc)
    g.add("psst", "psst", "password", "dump", PS + ["export"], provenance="round-1 argv", notes="", **psc)
    g.add("psst", "psst", "password", "run1", PS + ["--no-mask", N1, "--"] + child([N1]), provenance="round-1 argv", notes="", **psc)
    g.add("psst", "psst", "password", "run1-masked", PS + [N1, "--"] + child([N1], raw=True), mark=r"\[REDACTED\]", provenance="round-1 argv", notes="", **psc)

    # ---------------------------------------------------------------- vault / openbao dev servers (+ one-request read rows)
    # The dev server is in memory, so the data is (re)loaded by the daemon itself at every start, from an age file the
    # setup step wrote (the fixture is encrypted at rest in the entrant dir, to a key in the entrant dir).
    for tool, port in (("vault", 18300), ("openbao", 18200)):
        B = ("{tools}/" + tool + "/" + ("bao" if tool == "openbao" else "vault")) if mac else ("/opt/tools/bin/" + ("bao" if tool == "openbao" else "vault"))
        addr = f"http://127.0.0.1:{port}"
        tenv = {"VAULT_ADDR": addr, "VAULT_TOKEN": "bench-dummy-root", "HOME": "{home}", "PATH": UB}
        if tool == "openbao":
            tenv = {"BAO_ADDR": addr, "BAO_TOKEN": "bench-dummy-root", **tenv}
        vsetup = [{"argv": [SH, "-c", T("mkdir -p {entrant}/keys && <KG> -o {entrant}/keys/seed.key 2>/dev/null && "
                                        "{ printf '{'; s=''; while IFS='=' read -r k v; do printf '%s\"%s\":\"%s\"' \"$s\" \"$k\" \"$v\"; s=','; done; printf '}'; } "
                                        "| <AGE> -e -i {entrant}/keys/seed.key -o {entrant}/seed.json.age && "
                                        "printf 'X-Vault-Token: bench-dummy-root\\n' > {entrant}/hdr", KG=AGEKG, AGE=AGE)],
                   "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": TP + UB}, "stdin": "fixture:main"}]
        dseed = T("<AGE> -d -i {entrant}/keys/seed.key {entrant}/seed.json.age", AGE=AGE)
        drun = T("<B> server -dev -dev-root-token-id=bench-dummy-root -dev-listen-address=127.0.0.1:<P> -dev-no-store-token >/dev/null 2>&1 & "
                 "i=0; until /usr/bin/curl -sf -o /dev/null <A>/v1/sys/health; do i=$((i+1)); [ $i -gt 300 ] && exit 1; /bin/sleep 0.1; done; "
                 "<SEED> | <B> kv put -mount=secret bench - >/dev/null && <B> secrets enable -path=kv1 -version=1 kv >/dev/null && "
                 "<SEED> | <B> write kv1/bench - >/dev/null; wait", B=B, P=str(port), A=addr, SEED=dseed)
        g.entrant(tool, tool, vsetup,
                  daemons=[{"argv": [SH, "-c", drun], "env": tenv,
                            "ready": ["/usr/bin/curl", "-sf", "-o", "/dev/null", "-H", "@{entrant}/hdr", f"{addr}/v1/kv1/bench"]}])
        vc2 = dict(version="2.2.2" if tool == "vault" else "2.7.3", artifact=B, key="server", resident="server", env=tenv, mode="dev server (in memory, unsealed, TLS off)")
        g.add(tool, tool, "kv2-cli", "get1", [B, "kv", "get", f"-field={N1}", "secret/bench"], provenance="round-1 argv", notes="kv get does a mount preflight request first", **vc2)
        g.add(tool, tool, "kv1-read", "get1", [B, "read", f"-field={N1}", "kv1/bench"], provenance="audit fix, unverified",
              notes="ONE request: `read -field` on a KV v1 mount (on KV v2, -field selects top-level keys only)", **vc2)
        g.add(tool, tool, "kv2-cli", "dump", [B, "kv", "get", "-format=json", "secret/bench"], provenance="round-1 argv", notes="", **vc2)
        g.add(tool, tool, "http", "dump", ["/usr/bin/curl", "-fsS", "-H", "@{entrant}/hdr", f"{addr}/v1/secret/data/bench"], provenance="round-1 argv",
              notes="the tool's API time: one curl GET, token in a header FILE (not argv)", **{**vc2, "artifact": "/usr/bin/curl"})
        g.add(tool, tool, "kv1-read", "miss", [B, "read", f"-field={MISS}", "kv1/bench"], provenance="new, unverified", notes="", **vc2)

    # ---------------------------------------------------------------- Mac-only: security CLI on a throwaway keychain file
    if mac:
        g.entrant("security", "macOS security", [kc_setup("bench")], daemons=[KC_DAEMON])
        sc = dict(version="macOS 27", artifact="/usr/bin/security", key="OS keychain", resident="daemon", env={"HOME": "{home}", "PATH": UB},
                  mode="non-default: throwaway keychain file, not in the search list")
        g.add("security", "security", "keychain-file", "get1", ["/usr/bin/security", "find-generic-password", "-a", "bench", "-w", "-s", N1, KCF],
              provenance="round-1 argv", notes="securityd is the resident process", **sc)
        g.add("security", "security", "keychain-file", "miss", ["/usr/bin/security", "find-generic-password", "-a", "bench", "-w", "-s", MISS, KCF],
              provenance="new, unverified", notes="", **sc)
        g.add("security", "security", "keychain-file", "par20", ["/usr/bin/security", "find-generic-password", "-a", "bench", "-w", "-s", N1, KCF],
              provenance="new, unverified", notes="", **sc)
        g.skipped += [
            {"tool": "varlock Secure Enclave helper (macOS default)", "why": "VarlockEnclave.app can raise a GUI or biometric prompt and uses the keychain (rule 2)"},
            {"tool": "psst default keychain mode", "why": "login keychain only (rule 2)"},
            {"tool": "secretspec keyring, dotenvx OS store", "why": "login keychain (rule 2)"},
            {"tool": "keepassxc-cli, rbw, bw", "why": "ran only in the Linux container in round 1; a Mac setup needs a KeePassXC app bundle or a local "
                                                     "Vaultwarden build, neither trivial nor sandbox-safe here"},
        ]
    # ---------------------------------------------------------------- Linux-only: keepassxc, rbw, bw (incl. bw serve)
    else:
        g.skipped += [{"tool": "dotenvx npm package under node", "why": "the bench image has no node (round-1 image); a Mac-only row"}]
        K = "/opt/tools/keepassxc/usr/bin/keepassxc-cli"
        g.entrant("keepassxc", "keepassxc-cli", [{"argv": [SH, "-c", T(
            "cd {entrant} && /usr/bin/head -c 64 /dev/urandom > kp.key && chmod 600 kp.key && <K> db-create -q --set-key-file kp.key default.kdbx && "
            "while IFS='=' read -r k v; do printf '%s\\n' \"$v\" | <K> add -q --no-password -k kp.key -p default.kdbx \"$k\" >/dev/null 2>&1 || exit 1; done", K=K)],
            "env": {"HOME": "{home}", "TMPDIR": "{tmp}", "PATH": UB}, "stdin": "fixture:main"}])
        kc = dict(version="2.8.0", artifact=K, key="passphrase-wrapped", resident="none", env={"HOME": "{home}", "PATH": UB}, cwd="{entrant}",
                  mode="key file only, db-create defaults (AES-KDF 1000000 rounds)")
        g.add("keepassxc", "keepassxc", "default", "get1", [K, "show", "-q", "-s", "-a", "Password", "--no-password", "-k", "kp.key", "default.kdbx", N1],
              provenance="round-1 argv", notes="", **kc)

        # Vaultwarden (local, SQLite in the entrant dir, HTTPS on 127.0.0.1 with the image's throwaway CA). Each of rbw and bw
        # has its OWN instance (own uid, own data). Items are created with the official Bitwarden CLI (rbw add is answered 422 by
        # Vaultwarden 1.37.5); the item JSON is built by printf and handed to `bw encode | bw create item` on stdin, never argv.
        BW, RBW, VW = "/opt/tools/bin/bw", "/opt/tools/bin/rbw", "/opt/tools/bin/vaultwarden"
        EMAIL = "bench@example.invalid"

        def vw_start(port):
            return T("DATA_FOLDER={entrant}/vw ROCKET_ADDRESS=127.0.0.1 ROCKET_PORT=<P> WEB_VAULT_ENABLED=false SIGNUPS_ALLOWED=true "
                     "I_REALLY_WANT_VOLATILE_STORAGE=true ENABLE_WEBSOCKET=false ROCKET_TLS='{certs=\"/opt/fasb/tls/cert.pem\",key=\"/opt/fasb/tls/key.pem\"}' "
                     "DOMAIN=https://127.0.0.1:<P> LOG_LEVEL=warn <VW> >>{entrant}/vw.log 2>&1 & vwpid=$!; i=0; "
                     "until /usr/bin/curl -sf -o /dev/null https://127.0.0.1:<P>/alive; do i=$((i+1)); [ $i -gt 300 ] && exit 1; /bin/sleep 0.1; done",
                     P=str(port), VW=VW)

        def vw_fill(port):
            return T("mkdir -p {entrant}/vw {entrant}/bwdata && " + vw_start(port) + " && "
                     "/usr/bin/python3 -I -c 'import os, sys; sys.argv = [\"vw_register.py\", \"https://127.0.0.1:<P>\", \"<EM>\", os.environ[\"BW_PASSWORD\"]]; "
                     "exec(compile(open(\"/bench/setup/vw_register.py\").read(), \"vw_register.py\", \"exec\"))' >/dev/null && "
                     "<BW> config server https://127.0.0.1:<P> >/dev/null && BW_SESSION=$(<BW> login <EM> --passwordenv BW_PASSWORD --raw) && export BW_SESSION && "
                     "while IFS='=' read -r k v; do printf '{\"type\":1,\"name\":\"%s\",\"notes\":null,\"favorite\":false,\"reprompt\":0,\"organizationId\":null,"
                     "\"folderId\":null,\"collectionIds\":null,\"login\":{\"username\":null,\"password\":\"%s\",\"totp\":null,\"uris\":[]}}' \"$k\" \"$v\" "
                     "| <BW> encode | <BW> create item >/dev/null 2>&1 || exit 1; done && <BW> sync >/dev/null", P=str(port), EM=EMAIL, BW=BW)
        bwenv = {"BW_PASSWORD": DUMMY_PASS, "BITWARDENCLI_APPDATA_DIR": "{entrant}/bwdata", "NODE_EXTRA_CA_CERTS": "/opt/fasb/tls/ca.pem",
                 "HOME": "{home}", "TMPDIR": "{tmp}", "PATH": "/opt/tools/bin:" + UB}
        PIN = ("printf '#!/bin/sh\\n# pinentry stub: answers GETPIN with the DUMMY master password from the agent environment\\necho \"OK ready\"\\n"
               "while IFS= read -r l; do case \"$l\" in GETPIN*) echo \"D <PW>\"; echo OK;; BYE*) echo OK; exit 0;; *) echo OK;; esac; done\\n' "
               "> {entrant}/pinentry.sh && chmod 700 {entrant}/pinentry.sh")
        rbw_cfg = T("<R> config set email <EM> && <R> config set base_url https://127.0.0.1:8222 && <R> config set pinentry {entrant}/pinentry.sh && "
                    "<R> config set lock_timeout 86400", R=RBW, EM=EMAIL)
        g.entrant("rbw", "rbw", [{"argv": [SH, "-c", T(PIN, PW=DUMMY_PASS) + " && " + vw_fill(8222) + " && " + rbw_cfg + T(
            " && <R> login && <R> unlock && <R> sync; rc=$?; <R> stop-agent >/dev/null 2>&1; kill $vwpid; exit $rc", R=RBW)],
            "env": bwenv, "stdin": "fixture:main"}],
            daemons=[{"argv": [SH, "-c", idle_supervisor(vw_start(8222) + T(" && <R> unlock && <R> sync", R=RBW),
                                                       T("<R> stop-agent >/dev/null 2>&1", R=RBW), "{entrant}/rbw.ready")],
                      "env": bwenv, "ready": ["/usr/bin/test", "-f", "{entrant}/rbw.ready"]}])
        g.add("rbw", "rbw", "agent", "get1", [RBW, "get", N1], version="1.15.0", artifact=RBW, key="passphrase-wrapped",
              resident="agent", env={"HOME": "{home}", "PATH": "/opt/tools/bin:" + UB}, provenance="round-1 argv",
              notes="rbw-agent unlocked, local synced copy; own local Vaultwarden 1.37.5 on 127.0.0.1:8222 (HTTPS, throwaway CA)")
        g.entrant("bw", "bw", [{"argv": [SH, "-c", vw_fill(8223) + "; rc=$?; kill $vwpid; exit $rc"], "env": bwenv, "stdin": "fixture:main"}],
                  daemons=[{"argv": [SH, "-c", idle_supervisor(
                      vw_start(8223) + T(" && umask 077 && <BW> unlock --passwordenv BW_PASSWORD --raw > {entrant}/session && [ -s {entrant}/session ] && "
                                         "BW_SESSION=$(/bin/cat {entrant}/session) <BW> serve --hostname 127.0.0.1 --port 8087 >/dev/null 2>&1 & "
                                         "i=0; until /usr/bin/curl -sf -o /dev/null http://127.0.0.1:8087/status; do i=$((i+1)); [ $i -gt 300 ] && break; /bin/sleep 0.1; done",
                                         BW=BW),
                      ":", "{entrant}/bw.ready")],
                      "env": bwenv, "ready": ["/usr/bin/test", "-f", "{entrant}/bw.ready"]}])
        bwe = {"HOME": "{home}", "BITWARDENCLI_APPDATA_DIR": "{entrant}/bwdata", "NODE_EXTRA_CA_CERTS": "/opt/fasb/tls/ca.pem", "PATH": UB}
        g.add("bw", "bw", "cli", "get1", [SH, "-c", f'BW_SESSION="$(/bin/cat {{entrant}}/session)" exec {BW} get password {N1}'], version="2026.11.1",
              artifact=BW, key="server", resident="server", env=bwe, composition=True, provenance="audit fix, unverified",
              notes="COMPOSITION: /bin/sh reads the session key from a 0600 file written by the daemon step (never argv) and execs `bw get`; "
                    "no daemon in bw itself, every call loads and decrypts the local vault copy")
        g.add("bw", "bw", "serve", "get1",
              [SH, "-c", f"/usr/bin/curl -fsS 'http://127.0.0.1:8087/list/object/items?search={N1}' | /usr/bin/jq -j '.data.data[0].login.password'"],
              version="2026.11.1", artifact=BW, key="server", resident="server", env=bwe, composition=True,
              mode="non-default: bw serve on 127.0.0.1:8087 (documented fast path)", provenance="audit fix, unverified",
              notes="COMPOSITION (curl | jq in /bin/sh) against `bw serve`; endpoint shape from the Vault Management API docs")

    return g


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("mac", "linux"):
        sys.exit(__doc__)
    sf = a[a.index("--secrets-fast") + 1] if "--secrets-fast" in a else None
    g = build(a[0], sf)
    ids = [c["id"] for c in g.cases]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    for c in g.cases:
        assert c["entrant"] in g.entrants, c["id"]
    out = {"schema": "asb-cases/0.2", "protocol": "v0.2", "machine": a[0], "generator": "gen_cases.py",
           "secrets_fast_source": os.path.realpath(sf) if sf else None, "secrets_fast_sha256": sha(sf) if sf else None,
           "entrants": g.entrants, "cases": g.cases, "skipped": g.skipped}
    with open(a[1], "w") as f:
        json.dump(out, f, indent=1)
    by = {}
    for c in g.cases:
        by[c["provenance"]] = by.get(c["provenance"], 0) + 1
    print(f"wrote {a[1]}: {len(g.cases)} cases, {len(g.entrants)} entrants; provenance {by}; "
          f"entrants without setup: {sorted(k for k, v in g.entrants.items() if v['setup_status'] != 'written' and k != 'floors')}")


if __name__ == "__main__":
    main()
