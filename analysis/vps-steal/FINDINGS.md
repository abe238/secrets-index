# VPS main discards: cause is CPU steal, not zombies and not a bad gauge (2026-12-02 10:30 PT)

Question: should VPS main sessions be judged by the par20 outside-CPU probe rule instead of the 1-minute load
rule (option A, chosen by the benchmark author 2026-12-02)? Check run first: did rounds and sessions the load rule flagged actually
run slower? Data: the 10 VPS main sessions (seeds 20 to 29) and 5 par20 sessions, copied from
the bench host's results copy (path removed at packaging); host sysstat (sa24 to sa02). Scripts and raw output in this folder.

## Result: option A NOT applied; coord.py unchanged (still 2c71a0d1)

1. Sessions got slower over the night. Per-case median against the two kept sessions (seeds 21, 22), median
   over cases: seed 20 0.98, 23 1.07, 24 1.10, 25 1.12, 26 1.09, 27 1.13, 28 1.20, 29 1.16 (loadcheck.out).
   Seeds 28 and 29 ran after the --init recreate with 0 zombies and were the slowest, so zombies were not the cause.
2. Within a session, rounds with pre-round load over 4 ran slower than the rest in 6 of 10 sessions (median
   ratio 1.04 to 1.07; even/odd round split, the noise floor, 0.99 to 1.01).
3. Host CPU steal (time other tenants of the VM host take from this VM) tracks the slowdown: 2026-12-02 UTC
   10:00 to 12:00 (02:00 to 04:00 PT) 1% to 4%, 12:00 to 16:00 (04:00 to 08:00 PT) 5% to 14% (sar02.txt). On 7
   earlier nights steal was mostly 1% to 2% at those hours (steal.txt). No swap activity (sar -W about 0).
   This is a correlation across 10 sessions, not a controlled test.
4. The probe rule would have kept these sessions: VPS par20 probes read 0.2 to 3.9 outside cores (median 0.5 to
   1.5), always under the threshold of 4, while load1 was over 4 in 77 to 161 of 300 rounds. Steal of 14% is
   about 1.1 cores, yet it slowed reads by up to 20%. So the probe rule is too blind for this host, and the load
   rule was discarding sessions that really were slower. The earlier claim "the load average does not measure
   contention on this VPS" was wrong.
5. The paired verdict does not depend on it: in every one of the 10 sessions, fast or slow, secrets-fast
   software rows beat every rival row of the same op (65 of 65 pairs, closest 3.9x; paired.txt). Our get1
   median moved from 1.41 to 1.72 ms, fnox's from 10.06 to 13.18 ms. This is a per-session median check, not
   the stats.py interval rule; the claim still needs 5 kept sessions and stats.py.

## Consequence

Keep the load rule (protocol unchanged). The VPS needs more starts on quieter nights to reach 5 kept main
sessions. Report Linux absolute times with the steal caveat (shared VPS, numbers vary with neighbors).
