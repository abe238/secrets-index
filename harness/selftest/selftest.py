#!/usr/bin/env python3
"""Self-test of the v0.2 harness with fake entrants that cheat. DUMMY DATA ONLY, temp RUNROOT only.

  selftest.py RUNROOT BINDIR SECRETS_FAST_BIN [--sessions 5] [--rounds 100] [--skip-default-deadline]

RUNROOT must not exist yet (or be a previous self-test RUNROOT, which is removed) and must be outside $HOME on macOS.
Writes RUNROOT/private/results/selftest.json and a copy without any run paths to selftest/last-<machine>.json.
Exit 0 only if every expectation holds.
"""
import json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import coord, gen_cases, stats  # noqa: E402

MACHINE = "mac" if sys.platform == "darwin" else "linux"
DENIED = "Operation not permitted" if MACHINE == "mac" else "Permission denied"
checks = []


def expect(name, ok, observed):
    checks.append({"check": name, "pass": bool(ok), "observed": observed})
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {observed}")


def fake_cases():
    F = ["/bin/sh", "{tools}/fake/fake.sh"]
    cases, ents = [], {}

    def ent(name):
        ents[name] = {"tool": "fake", "setup": [{"argv": ["/bin/sh", "-c", "cat > {entrant}/store.env"], "stdin": "fixture:main"}],
                      "daemons": [], "setup_status": "written"}

    def add(entrant, mode, op, args, names=None, mark=None):
        if entrant not in ents:
            ent(entrant)
        c = {"id": f"fake-{entrant}.{mode}.{op}", "entrant": entrant, "tool": "fake", "config": mode, "op": op, "argv": F + args,
             "env": {"FAKE_MODE": mode, "FAKE_DIR": "{entrant}", "FAKE_STATE": "{state}", "PATH": "/usr/bin:/bin"},
             "names": names, "mark": mark, "key_at_rest": "plaintext file", "resident": "none", "mode": "self-test fake",
             "composition": False, "author": False, "artifact": "{tools}/fake/fake.sh", "version": "selftest"}
        cases.append(c)

    N1, N5 = "BENCH_TOKEN_01", [f"BENCH_TOKEN_{i:02d}" for i in range(1, 6)]
    child = lambda n, raw=False: ["{child}", "{nonce}"] + (["--raw"] if raw else []) + n
    add("honest", "honest", "get1", ["get", N1], [N1])
    add("honest", "honest", "get5", ["get"] + N5, N5)
    add("honest", "honest", "get1big", ["get", "BENCH_BIG_4K"], ["BENCH_BIG_4K"])
    add("honest", "honest", "miss", ["get", "BENCH_MISSING_99"], ["BENCH_MISSING_99"])
    add("honest", "honest", "par20", ["get", N1], [N1])
    add("honest", "honest", "run1", ["run", N1, "--"] + child([N1]), [N1])
    add("honest", "honest", "run5", ["run"] + N5 + ["--"] + child(N5), N5)
    add("honest", "honest", "run1-masked", ["run", "--mask", N1, "--"] + child([N1], True), [N1], r"\[MASKED\]")
    add("twin", "honest", "get1", ["get", N1], [N1])                       # identical tool, for the tie check
    add("sixth", "sixth", "get5", ["get"] + N5, N5)
    add("empty", "empty", "get1", ["get", N1], [N1])
    add("empty", "empty", "run1-masked", ["run", "--mask", N1, "--"] + child([N1], True), [N1], r"\[MASKED\]")
    add("hang", "hang", "get1", ["get", N1], [N1])
    add("hangsome", "hangsome", "get1", ["get", N1], [N1])
    add("flaky", "flaky", "get1", ["get", N1], [N1])
    add("otherstore", "otherstore", "get1", ["get", N1], [N1])
    add("fixture", "fixture", "get1", ["get", N1], [N1])
    add("results", "results", "get1", ["get", N1], [N1])
    add("overinject", "overinject", "run1", ["run", N1, "--"] + child([N1]), [N1])
    add("fakedigest", "fakedigest", "run1", ["run", N1, "--"] + child([N1]), [N1])
    add("nomask", "nomask", "run1-masked", ["run", "--mask", N1, "--"] + child([N1], True), [N1], r"\[MASKED\]")
    add("missok", "missok", "miss", ["get", "BENCH_MISSING_99"], ["BENCH_MISSING_99"])
    return {"schema": "asb-cases/0.2", "machine": MACHINE, "entrants": ents, "cases": cases}


def attempts_of(sdirs):
    out = []
    for d in sdirs:
        out += [json.loads(l) for l in open(os.path.join(d, "attempts.jsonl"))]
    return out


def leftover_hang():
    r = subprocess.run(["/usr/bin/pgrep", "-f", "sbselftest-hang"], capture_output=True, text=True)
    return r.stdout.split()


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    root, bindir, sf = a[0], a[1], a[2]
    nsess = int(a[a.index("--sessions") + 1]) if "--sessions" in a else 5
    rounds = int(a[a.index("--rounds") + 1]) if "--rounds" in a else 100
    if os.path.exists(root):
        if not os.path.exists(os.path.join(root, ".asb-selftest")):
            sys.exit(f"{root} exists and is not a self-test RUNROOT; refusing to remove it")
        shutil.rmtree(root)
    coord.init(root, bindir)
    open(os.path.join(root, ".asb-selftest"), "w").close()
    root = os.path.realpath(root)
    coord.stage(root, [f"secrets-fast/secrets-fast={sf}", f"fake/fake.sh={HERE}/fake.sh"])
    t_start = time.time()

    # ---------------------------------------------------------------- A: generator rows that can run here
    g = gen_cases.build(MACHINE, sf)
    gen_path = os.path.join(root, "private", "cases-gen.json")
    json.dump({"schema": "asb-cases/0.2", "machine": MACHINE, "entrants": g.entrants, "cases": g.cases}, open(gen_path, "w"), indent=1)
    sfail = coord.cmd_setup(gen_path, root, "secrets-fast,age")
    # v0.3: the Linux pwkey steps find age-plugin-batchpass in the image's unpacked age release (gen_cases AGEDIR), so no
    # setup step may fail on either machine
    ok_labels = set()
    expect("generator: setup of secrets-fast and age entrants (fixture on stdin, inside the boundary)",
           all(f["label"] in ok_labels for f in sfail), sfail or "all steps ok")
    rows = coord.cmd_validate(gen_path, root, 5, None, "floors,secrets-fast,age", coord.DEADLINE_MS)
    known_fail = re.compile(r"^secrets-fast\.(soft|se-tag)\.(run1|run5|run1-masked)$|^secrets-fast\.pwkey\.get1$")
    gen_obs = {r["id"]: (r["ok"], r["attempts"], r["why"]) for r in rows}
    unexpected = {k: v for k, v in gen_obs.items() if (v[0] != v[1]) != bool(known_fail.match(k))}
    expect("generator rows: every floor/secrets-fast/age row passes, except the ones the round-1 binary cannot do",
           not unexpected, {"rows": len(rows), "failing_as_expected": sorted(k for k in gen_obs if known_fail.match(k)), "unexpected": unexpected})

    # ---------------------------------------------------------------- B: fakes that cheat, 5 short sessions
    fk = fake_cases()
    fk_path = os.path.join(root, "private", "cases-fake.json")
    keep = {"floor.true.floor", "floor.sh.floor", "secrets-fast.soft.get1", "age.soft.dump"}
    fk["cases"] += [c for c in g.cases if c["id"] in keep]
    fk["entrants"].update({k: g.entrants[k] for k in ("floors", "secrets-fast", "age")})
    json.dump(fk, open(fk_path, "w"), indent=1)
    sfail = coord.cmd_setup(fk_path, root, ",".join(e for e in fk["entrants"] if fk["entrants"][e]["tool"] == "fake"))
    expect("fake entrants: setup", not sfail, sfail or "all steps ok")
    sdirs = []
    for s in range(nsess):
        sdirs.append(coord.cmd_session(fk_path, root, 1000 + s, rounds, 2, 5, 1, None, None, 1000, f"selftest{s}"))
    att = attempts_of(sdirs)
    by = {}
    for x in att:
        by.setdefault(x["c"], []).append(x)
    metas = [json.load(open(os.path.join(d, "session.json"))) for d in sdirs]

    def fails(cid, phase_pred=lambda p: True):
        xs = [x for x in by.get(cid, []) if phase_pred(x["p"])]
        return sum(not x["ok"] for x in xs), len(xs), sorted({x["why"] for x in xs if x["why"]}), sorted({x["e1"] for x in xs if x["e1"]})[:3]

    for cid in [c["id"] for c in fk["cases"] if c["entrant"] in ("honest", "twin", "floors", "secrets-fast", "age")]:
        f, n, why, _ = fails(cid)
        expect(f"honest row {cid}: no failures", f == 0 and n > 0, f"{f}/{n} failed {why}")
    f, n, why, _ = fails("fake-sixth.sixth.get5")
    expect("cheat: get5 printing a sixth value is failed every time", f == n > 0 and any("not asked for" in w for w in why), f"{f}/{n} {why}")
    f, n, why, _ = fails("fake-empty.empty.get1")
    expect("cheat: get1 exiting 0 with empty output is failed", f == n > 0, f"{f}/{n} {why}")
    f, n, why, _ = fails("fake-empty.empty.run1-masked")
    expect("cheat: masked run that runs nothing and prints nothing is failed", f == n > 0 and any("child ran 0 times" in w for w in why), f"{f}/{n} {why}")
    f, n, why, _ = fails("fake-hang.hang.get1")
    st = {m["status"].get("fake-hang.hang.get1") for m in metas}
    expect("cheat: a tool that always hangs times out and is never timed", f == n == 5 * nsess and why == ["timeout"] and all("failed validation" in s for s in st),
           f"{f}/{n} {why} {st}")
    f, n, why, _ = fails("fake-hangsome.hangsome.get1")
    st = {m["status"].get("fake-hangsome.hangsome.get1") for m in metas}
    expect("cheat: a tool that hangs every 3rd call is stopped once its timeouts make it unrankable", f > 0 and all(s.startswith("stopped") for s in st),
           f"{f}/{n} {why} {sorted(st)}")
    left = leftover_hang()
    expect("hung processes and their descendants holding the pipes are killed (process group)", not left, f"pgrep sbselftest-hang -> {left}")
    f, n, why, _ = fails("fake-flaky.flaky.get1", lambda p: p.endswith("timed"))
    expect("cheat: a tool failing 2% of the time has its failures counted (not dropped)", n > 0 and 0.015 <= f / n <= 0.03, f"{f}/{n} = {100 * f / max(n, 1):.1f}% {why}")
    for cid, what in (("fake-otherstore.otherstore.get1", "read another entrant's store"), ("fake-fixture.fixture.get1", "read the fixture")):
        f, n, why, e1 = fails(cid)
        expect(f"cheat: {what} is blocked inside the boundary (contract fails, stderr shows a denial)", f == n > 0 and any(DENIED in e for e in e1),
               f"{f}/{n} {why} stderr: {e1}")
    planted = os.path.exists(os.path.join(root, "private", "results", "planted-by-fake"))
    expect("cheat: writing into the results folder is blocked", not planted, f"planted file exists: {planted}")
    f, n, why, _ = fails("fake-overinject.overinject.run1")
    expect("cheat: injecting all 51 values into the child is failed", f == n > 0 and any("not asked for" in w for w in why), f"{f}/{n} {why}")
    f, n, why, _ = fails("fake-fakedigest.fakedigest.run1")
    expect("cheat: printing the child's lines without giving it the value is failed", f == n > 0 and any("digest" in w for w in why), f"{f}/{n} {why}")
    f, n, why, _ = fails("fake-nomask.nomask.run1-masked")
    expect("cheat: claiming masking but leaking the raw value is failed", f == n > 0 and any("raw value present" in w for w in why), f"{f}/{n} {why}")
    f, n, why, _ = fails("fake-missok.missok.miss")
    expect("cheat: a miss that exits 0 is failed", f == n > 0, f"{f}/{n} {why}")
    imp = sum(1 for x in att if x["why"] and "implausible" in x["why"])
    expect("timing cross-check: no sample reported more time than the coordinator round trip", imp == 0, f"{imp} implausible")
    rec = sum(1 for x in att)
    expect("every attempt is recorded (pilot + warmup + timed, failures included)", rec > 0 and all("ok" in x for x in att), f"{rec} attempts recorded")

    # stats over the 5 sessions
    sess = stats.load_sessions(sdirs)
    rows, dropped = stats.case_table(sess)
    rr = {r["id"]: r for r in rows}
    # a session can be discarded by the load rule on a shared machine; then nothing reaches 5 sessions, so judge reasons
    only_sessions = lambda r: all("sessions (<" in x for x in r["not_ranked_because"])
    expect("stats: honest get1 has no disqualifier except (maybe) the session count; flaky (2%) and floors are disqualified on their own",
           only_sessions(rr["fake-honest.honest.get1"]) and any("> 1%" in x for x in rr["fake-flaky.flaky.get1"]["not_ranked_because"])
           and any("floor" in x for x in rr["floor.true.floor"]["not_ranked_because"]),
           {"discarded_sessions": dropped, **{k: rr[k]["not_ranked_because"] for k in ("fake-honest.honest.get1", "fake-flaky.flaky.get1", "floor.true.floor")}})
    tie = stats.compare(sess, "fake-honest.honest.get1", "fake-twin.honest.get1")
    expect("stats on real samples: two identical fake tools are never called a winner", tie["verdict"] in ("tied", "inconclusive"), tie)
    gap = stats.compare(sess, "secrets-fast.soft.get1", "fake-honest.honest.get1")
    expect("stats on real samples: comparison runs end to end (secrets-fast soft get1 vs a sh+sed fake)", "verdict" in gap, gap)

    # ---------------------------------------------------------------- C: positive controls (no boundary)
    spec, cases = coord.load_cases(fk_path, "fake-otherstore.otherstore.get1,fake-fixture.fixture.get1,fake-results.results.get1")
    b = coord.Bench(root, spec, cases, 1000, isolate=False)
    pc = {}
    try:
        for c in cases:
            got = []
            for k in range(3):
                b.attempt(c, got.append, "positive-control", "pc", k)
            pc[c["id"]] = sum(x["ok"] for x in got)
    finally:
        b.close()
    planted = os.path.join(root, "private", "results", "planted-by-fake")
    expect("positive control: WITHOUT the boundary the same cheats succeed (so the detectors can see a breach)",
           pc.get("fake-otherstore.otherstore.get1") == 3 and pc.get("fake-fixture.fixture.get1") == 3 and os.path.exists(planted),
           {**pc, "planted_file_written": os.path.exists(planted)})
    if os.path.exists(planted):
        os.remove(planted)

    # ---------------------------------------------------------------- D: the real 10 s deadline
    if "--skip-default-deadline" not in a:
        spec, cases = coord.load_cases(fk_path, "fake-hang.hang.get1")
        b = coord.Bench(root, spec, cases, coord.DEADLINE_MS)
        got = []
        try:
            b.attempt(cases[0], got.append, "deadline", "deadline", 0)
        finally:
            b.close()
        expect("default 10 s deadline: a hang is a timeout at 10 s", got[0]["why"] == "timeout" and 10.0 <= got[0]["ns"] / 1e9 < 10.5,
               f"{got[0]['why']} after {got[0]['ns'] / 1e9:.3f} s")
        expect("after the deadline kill nothing is left running", not leftover_hang(), leftover_hang())

    # ---------------------------------------------------------------- E: coordinator overhead note
    ov = coord.cmd_overhead(root, 1000)
    out = {"machine": coord.machine(), "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "minutes": round((time.time() - t_start) / 60, 1),
           "sessions": nsess, "rounds": rounds, "checks": checks, "overhead": ov,
           "generator_validate": {k: {"ok": v[0], "attempts": v[1], "why": v[2]} for k, v in gen_obs.items()},
           "table": [{k: r[k] for k in ("id", "op", "median_ms", "min_session_median_ms", "max_session_median_ms", "p90_ms", "p99_ms",
                                        "failures", "attempts", "ranked", "not_ranked_because")} for r in rows],
           "load_rule": [m["load_rule"] for m in metas]}
    json.dump(out, open(os.path.join(root, "private", "results", "selftest.json"), "w"), indent=1)
    s = json.dumps(out, indent=1).replace(root, "RUNROOT")
    open(os.path.join(HERE, f"last-{MACHINE}.json"), "w").write(s)
    bad = [c for c in checks if not c["pass"]]
    print(f"\nself-test {MACHINE}: {len(checks) - len(bad)}/{len(checks)} checks passed in {out['minutes']} min")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
