#!/usr/bin/env python3
"""Unit tests for stats.py on synthetic sessions (temp dirs only).  Run: python3 -I test_stats.py"""
import json, os, random, shutil, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stats  # noqa: E402


def make_session(root, name, rounds, cases, seed, load=None, cores=8, fail=None, offset=0.0, passes=None):
    """cases: {id: (base_ms, sd_ms)}. offset: a per-session shift common to every case (machine state).
    fail: {id: set(rounds)} attempts that fail their contract."""
    rng = random.Random(seed)
    d = os.path.join(root, name)
    os.makedirs(d)
    fail = fail or {}
    with open(os.path.join(d, "attempts.jsonl"), "w") as f:
        for r in range(rounds):
            drift = offset + 0.002 * r  # slow drift inside a session, common to all cases
            for cid, (base, sd) in cases.items():
                ms = max(0.05, base + drift + rng.gauss(0, sd))
                ok = r not in fail.get(cid, set())
                f.write(json.dumps({"s": name, "p": "fast-timed", "r": r, "c": cid, "ns": int(ms * 1e6), "ok": ok,
                                    "why": None if ok else "exit 1"}) + "\n")
    ld = load if load is not None else [0.5] * rounds
    over = sum(1 for x in ld if x > cores / 2)
    meta = {"session": name, "cases": {c: {"op": "get1", "tool": c, "key_at_rest": "plaintext file", "resident": "none"} for c in cases},
            "status": {c: "complete" for c in cases}, "pass_of": passes or {c: "fast" for c in cases},
            "load_rule": {"cores": cores, "rounds_over": over, "rounds": len(ld), "discard": over > 0.05 * len(ld)}}
    with open(os.path.join(d, "session.json"), "w") as f:
        json.dump(meta, f)
    return d


class StatsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="asb-stats-")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def sessions(self, n, cases, rounds=300, **kw):
        dirs = [make_session(self.tmp, f"s{i}", rounds, cases, seed=100 + i, offset=kw.get("offsets", [0] * n)[i],
                             fail=kw.get("fail")) for i in range(n)]
        return stats.load_sessions(dirs)

    def test_null_is_never_a_winner(self):
        s = self.sessions(5, {"A": (5.0, 0.3), "B": (5.0, 0.3)})
        r = stats.compare(s, "A", "B", boot=500)
        self.assertIn(r["verdict"], ("tied", "inconclusive"))
        self.assertLessEqual(r["ci95"][0], 0.1)

    def test_known_shift_is_found_and_covered(self):
        s = self.sessions(5, {"A": (5.0, 0.3), "B": (7.0, 0.3)})
        r = stats.compare(s, "A", "B", boot=500)
        self.assertEqual(r["verdict"], "A faster")
        lo, hi = r["ci95"]
        self.assertTrue(lo <= -2.0 + 0.1 and hi >= -2.0 - 0.1, r)
        self.assertLess(hi, 0)
        r2 = stats.compare(s, "B", "A", boot=500)
        self.assertEqual(r2["verdict"], "B faster")

    def test_small_real_shift_is_a_tie(self):
        # 0.3 ms on 5 ms: the interval excludes zero but the shift is under the 0.5 ms margin -> tied
        s = self.sessions(5, {"A": (5.0, 0.05), "B": (5.3, 0.05)})
        r = stats.compare(s, "A", "B", boot=500)
        self.assertLess(r["ci95"][1], 0)
        self.assertEqual(r["verdict"], "tied")

    def test_relative_margin_applies_to_slow_cases(self):
        # 4 ms on 100 ms is above 0.5 ms but under 5% (5 ms) -> not a win
        s = self.sessions(5, {"A": (100.0, 0.2), "B": (104.0, 0.2)})
        r = stats.compare(s, "A", "B", boot=300)
        self.assertNotIn(r["verdict"], ("A faster", "B faster"))
        self.assertAlmostEqual(r["margin_ms"], 5.0, delta=0.1)

    def test_session_drift_cancels_in_pairs(self):
        # big per-session offsets shared by both cases; true difference 1 ms
        s = self.sessions(5, {"A": (5.0, 0.2), "B": (6.0, 0.2)}, offsets=[0, 3, 6, 9, 12])
        r = stats.compare(s, "A", "B", boot=500)
        self.assertEqual(r["verdict"], "A faster")
        self.assertAlmostEqual(r["median_diff_ms_a_minus_b"], -1.0, delta=0.1)
        rows, _ = stats.case_table(s)
        a = [x for x in rows if x["id"] == "A"][0]
        self.assertGreater(a["max_session_median_ms"] - a["min_session_median_ms"], 10)  # drift visible in the table

    def test_noisy_short_is_inconclusive(self):
        s = self.sessions(5, {"A": (20.0, 25.0), "B": (21.0, 25.0)}, rounds=20)
        r = stats.compare(s, "A", "B", boot=500)
        self.assertEqual(r["verdict"], "inconclusive")

    def test_pairs_only_where_both_ok(self):
        fail = {"B": set(range(0, 300, 2))}
        s = self.sessions(5, {"A": (5.0, 0.1), "B": (5.0, 0.1)}, fail=fail)
        pairs = stats.paired(s, "A", "B")
        n = sum(len(v) for blocks in pairs.values() for v in blocks.values())
        self.assertEqual(n, 5 * 150)

    def test_ranking_needs_99_percent(self):
        s = self.sessions(5, {"A": (5.0, 0.1), "B": (5.0, 0.1)}, fail={"A": set(range(6)), "B": set(range(3))})
        rows = {r["id"]: r for r in stats.case_table(s)[0]}
        self.assertFalse(rows["A"]["ranked"])  # 30 of 1500 failed = 2%
        self.assertTrue(rows["B"]["ranked"])   # 15 of 1500 = 1% -> exactly 99% met
        self.assertEqual(rows["A"]["failures"], 30)

    def test_needs_five_sessions(self):
        s = self.sessions(4, {"A": (5.0, 0.1)})
        rows = stats.case_table(s)[0]
        self.assertFalse(rows[0]["ranked"])

    def test_load_rule_discards(self):
        d1 = make_session(self.tmp, "hot", 100, {"A": (5, 0.1)}, 1, load=[9.0] * 6 + [1.0] * 94, cores=16)
        d2 = make_session(self.tmp, "ok", 100, {"A": (5, 0.1)}, 2, load=[9.0] * 5 + [1.0] * 95, cores=16)
        rows, dropped = stats.case_table(stats.load_sessions([d1, d2]))
        self.assertEqual(dropped, ["hot"])
        self.assertEqual(rows[0]["sessions"], 1)

    def test_different_passes_refused(self):
        d = make_session(self.tmp, "p", 50, {"A": (5, 0.1), "B": (300, 1)}, 3, passes={"A": "fast", "B": "slow"})
        with self.assertRaises(ValueError):
            stats.paired(stats.load_sessions([d]), "A", "B")

    def test_v03_par20_rows_rank_only_from_par20_sessions(self):
        dirs = []
        for i in range(5):
            dirs.append(make_session(self.tmp, f"main{i}", 50, {"A": (5, 0.1), "P": (9, 0.1)}, 10 + i))
            dirs.append(make_session(self.tmp, f"par{i}", 50, {"A": (50, 0.1), "P": (30, 0.1)}, 20 + i))
        for d in dirs:
            p = os.path.join(d, "session.json")
            m = json.load(open(p))
            m["kind"] = "par20" if "par" in os.path.basename(d) else "main"
            m["cases"]["P"]["op"] = "par20"
            json.dump(m, open(p, "w"))
        rows = {r["id"]: r for r in stats.case_table(stats.load_sessions(dirs))[0]}
        self.assertEqual((rows["A"]["sessions"], rows["P"]["sessions"]), (5, 5))
        self.assertAlmostEqual(rows["A"]["median_ms"], 5, delta=0.2)   # never from a par20 session
        self.assertAlmostEqual(rows["P"]["median_ms"], 30, delta=0.2)  # never from a main session
        self.assertTrue(rows["P"]["ranked"])
        # a session without "kind" (v0.2) still counts for every row it holds
        legacy = make_session(self.tmp, "legacy", 50, {"P": (9, 0.1)}, 99)
        self.assertEqual(stats.case_table(stats.load_sessions([legacy]))[0][0]["sessions"], 1)

    def test_v03_refuses_mixing_with_v02_sessions(self):
        # REVIEW finding 2: a v0.2 session (no kind, no spawn_env_added) pooled with v0.3 ones would count toward the
        # 5-session minimum. load_sessions must refuse the mix; each generation alone still loads.
        old = make_session(self.tmp, "v02", 50, {"A": (5, 0.1)}, 1)
        new = []
        for i, k in enumerate(("main", "par20")):
            d = make_session(self.tmp, f"v03{k}", 50, {"A": (5, 0.1)}, 2 + i)
            p = os.path.join(d, "session.json")
            m = json.load(open(p))
            m["kind"], m["spawn_env_added"] = k, {}
            json.dump(m, open(p, "w"))
            new.append(d)
        with self.assertRaises(ValueError):
            stats.load_sessions([old] + new)
        self.assertEqual(len(stats.load_sessions([old])), 1)
        self.assertEqual(len(stats.load_sessions(new)), 2)

    def test_deterministic(self):
        s = self.sessions(5, {"A": (5.0, 0.5), "B": (5.6, 0.5)})
        self.assertEqual(stats.compare(s, "A", "B", boot=300), stats.compare(s, "A", "B", boot=300))


class TestOutsideLoadRule(unittest.TestCase):
    """v0.3 par20 rule in coord.py: outside busy cores read in quiet probes between rounds, then the 5% rule."""

    def test_probe_judges_demand_not_received_cpu(self):
        # REVIEW finding 1: with 18 cores, outside processes that WANT 12 cores got only ~7 while 20 bench readers ran,
        # so a reading taken during the rounds kept the session. A quiet probe (bench idle) sees the 12 they want.
        import coord
        cores, cutoff, outside_demand, bench_demand = 18, 9.0, 12.0, 20.0
        received = cores * outside_demand / (outside_demand + bench_demand)  # what an in-round meter reads (~6.75)
        self.assertEqual(coord.load_verdict([received] * 300, cutoff), (0, False))  # the old reading keeps it
        # quiet probe: before round 0, after every PROBE_EVERY rounds, after the last; bench idle, so demand == received
        E = coord.OutsideCpu.PROBE_EVERY
        probes = [outside_demand] * (300 // E + 1)
        idx = [r // E for r in range(300)]
        per_round = coord.OutsideCpu.per_round(probes, idx)
        self.assertEqual(len(per_round), 300)
        self.assertEqual(coord.load_verdict(per_round, cutoff), (300, True))
        # a round takes the larger of the probes just before and just after it
        probes = [2.0] * 31
        probes[5] = 10.0  # one loaded probe: the E rounds before it and the E after it are over
        over, discard = coord.load_verdict(coord.OutsideCpu.per_round(probes, idx), cutoff)
        self.assertEqual((over, discard), (2 * E, True))
        self.assertEqual(coord.OutsideCpu.per_round([2.0, 3.0], [0] * 7), [3.0] * 7)

    def test_verdict_edges(self):
        import coord
        self.assertEqual(coord.load_verdict([2.0] * 100, 9.0), (0, False))
        self.assertEqual(coord.load_verdict([10.0] * 5 + [2.0] * 95, 9.0), (5, False))  # exactly 5%: kept
        self.assertEqual(coord.load_verdict([10.0] * 6 + [2.0] * 94, 9.0), (6, True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
