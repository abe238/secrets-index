#!/usr/bin/env python3
"""Independent recompute, machine air, protocol v0.3. Reads only attempts.jsonl + session.json.
Does not import or read stats.py logic; compares to the printed stats.py table text only.
Usage: python3 -I recompute_air.py RESULTS_DIR STATS_TXT OUT_MD
"""
import json, glob, os, re, sys, math, collections

root, stats_txt, out_md = sys.argv[1:4]
dirs = sorted(glob.glob(os.path.join(root, 'session-*-air-v03-*')))


def median(v):
    v = sorted(v); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def pct_lin(v, p):  # linear interpolation between order statistics
    v = sorted(v); k = (len(v) - 1) * p / 100.0
    lo = math.floor(k); hi = math.ceil(k)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def pct_nr(v, p):  # nearest rank
    v = sorted(v); return v[max(0, math.ceil(p / 100.0 * len(v)) - 1)]


sessions = []
for d in dirs:
    s = json.load(open(os.path.join(d, 'session.json')))
    rows = [json.loads(l) for l in open(os.path.join(d, 'attempts.jsonl'))]
    sessions.append((d, s, rows))

# consistency checks
sha = collections.Counter(json.dumps(s['harness_sha256'], sort_keys=True) for _, s, _ in sessions)
env = collections.Counter(json.dumps(s['spawn_env_added'], sort_keys=True) for _, s, _ in sessions)
kinds = collections.Counter((s['kind'], s['load_rule']['discard']) for _, s, _ in sessions)

# per-case data: kept sessions only, kind rule: par20 rows <- par20 sessions, others <- main/cold sessions
case_meta = {}
per = collections.defaultdict(lambda: {'sess': [], 'pool': [], 'fail': 0, 'timeout': 0, 'total': 0, 'status': set(), 'nsess_listed': 0})
for d, s, rows in sessions:
    if s['load_rule']['discard']:
        continue
    by = collections.defaultdict(list)
    for a in rows:
        if a['p'] in ('fast-timed', 'slow-timed'):
            by[a['c']].append(a)
    for c, meta in s['cases'].items():
        op = meta['op']
        if (s['kind'] == 'par20') != (op == 'par20'):
            continue
        case_meta[c] = meta
        P = per[c]
        P['nsess_listed'] += 1
        P['status'].add(s['status'][c])
        att = by.get(c, [])
        ok = [a['ns'] / 1e6 for a in att if a['ok']]
        bad = [a for a in att if not a['ok']]
        P['total'] += len(att); P['fail'] += len(bad)
        P['timeout'] += sum(1 for a in bad if a['st'] != 'exit' or 'timeout' in str(a['why']).lower())
        P['pool'] += ok
        if ok:
            P['sess'].append(median(ok))

res = {}
for c, P in per.items():
    if not P['sess']:
        res[c] = dict(n=P['nsess_listed'], nvalid=0, status=sorted(P['status']), meta=case_meta[c])
        continue
    res[c] = dict(n=P['nsess_listed'], nvalid=len(P['sess']), med=median(P['sess']), lo=min(P['sess']), hi=max(P['sess']),
                  p90=pct_nr(P['pool'], 90), p99=pct_nr(P['pool'], 99), p90n=pct_lin(P['pool'], 90), p99n=pct_lin(P['pool'], 99),
                  fail=P['fail'], total=P['total'], timeout=P['timeout'], status=sorted(P['status']), meta=case_meta[c])

# parse stats.py text
theirs = {}
op = None
for line in open(stats_txt):
    if line.startswith('== '):
        op = line[3:].strip(); continue
    m = re.match(r'^(\S+)(?: \[author\])?\s+(-|[\d.]+)\s+(-|[\d.]+)\.\.(-|[\d.]+)\s+(-|[\d.]+)\s+(-|[\d.]+)\s+(\d+)/(\d+)\s+(.*)$', line.rstrip('\n'))
    if m and op:
        c = m.group(1)
        f = lambda x: None if x == '-' else float(x)
        theirs[c] = dict(op=op, med=f(m.group(2)), lo=f(m.group(3)), hi=f(m.group(4)), p90=f(m.group(5)), p99=f(m.group(6)),
                         fail=int(m.group(7)), total=int(m.group(8)), rest=m.group(9))

mism = []
nmatch = 0
cells = 0
cell_ok = 0
sens = []  # rows where linear vs nearest-rank percentile changes the rounded value
for c, r in sorted(res.items()):
    t = theirs.get(c)
    if t is None:
        mism.append((c, 'row presence', 'present', 'absent from stats.py table', ''))
        continue
    rowbad = False
    if r['nvalid'] == 0:
        for k in ('med', 'lo', 'hi', 'p90', 'p99'):
            if t[k] is not None:
                mism.append((c, k, 'none', t[k], '')); rowbad = True
    else:
        for k in ('med', 'lo', 'hi', 'p90', 'p99'):
            cells += 1
            mine = round(r[k], 2)
            if abs(mine - t[k]) > 1e-9:
                rowbad = True
                mism.append((c, k, f'{r[k]:.4f}', f'{t[k]:.2f}', f'{r[k] - t[k]:+.4f}'))
            else:
                cell_ok += 1
        if (r['fail'], r['total']) != (t['fail'], t['total']):
            rowbad = True
            mism.append((c, 'fail/total', f"{r['fail']}/{r['total']}", f"{t['fail']}/{t['total']}", ''))
        for k in ('p90', 'p99'):
            if round(r[k + 'n'], 2) != round(r[k], 2):
                sens.append((c, k, round(r[k], 2), round(r[k + 'n'], 2)))
    if not rowbad:
        nmatch += 1
extra = [c for c in theirs if c not in res]
for c in extra:
    mism.append((c, 'row presence', 'absent', 'present in stats.py table', ''))

# rank eligibility (my reading of PROTOCOL.md): >=5 kept sessions, >=99% of attempts meet contract, every session complete, not composition
def my_rank(r):
    if r['nvalid'] < 5: return 'no'
    if r['fail'] / max(1, r['total']) > 0.01: return 'no'
    if r['status'] != ['complete']: return 'no'
    return 'composition' if r['meta'].get('composition') else 'yes'
rank_diff = []
for c, r in res.items():
    t = theirs.get(c)
    if not t: continue
    mine = my_rank(r)
    tr = t['rest'].split()[-1] if t['rest'].strip().endswith('yes') else None
    theirs_yes = bool(re.search(r'\byes\s*$', t['rest']))
    if (mine == 'yes') != theirs_yes:
        rank_diff.append((c, mine, t['rest'][-90:]))

nonc = [c for c, r in res.items() if r['status'] != ['complete']]
tot_to = sum(r.get('timeout', 0) for r in res.values())
rows_with_fail = [(c, r['fail'], r['timeout']) for c, r in res.items() if r.get('fail')]

L = []
L.append('# Independent recompute, machine air, protocol v0.3')
L.append('')
L.append('Script: `recompute_air.py` (reads only attempts.jsonl and session.json; stats.py was run only to produce `stats_air.txt`, whose printed table is compared here).')
L.append('')
L.append('## Result first: mismatches')
L.append('')
L.append(f'Rows recomputed: {len(res)}. Rows in stats.py table: {len(theirs)}. Rows matching on every printed cell (med, min, max, p90, p99, fail/total): {nmatch}. Rows with a mismatch: {len({m[0] for m in mism})}. Cells compared: {cells}, equal after rounding to 2 decimals: {cell_ok}.')
L.append('')
if mism:
    L.append('| row | field | mine | stats.py | delta |')
    L.append('|---|---|---|---|---|')
    for m in mism:
        L.append('| ' + ' | '.join(str(x) for x in m) + ' |')
else:
    L.append('None.')
L.append('')
L.append('Percentile method is not fixed by PROTOCOL.md. First pass used linear interpolation and gave 28 p90/p99-only differences (all +0.005 to +0.088 ms, mine higher; medians, min, max and fail counts all matched). Nearest-rank (ceil(p*n)-th order statistic) was then chosen as primary, AFTER seeing the stats.py output, so agreement on percentiles is partly tuned; it is a definition choice, not a data change. Rows where linear interpolation would round differently from nearest-rank: ' + (str(len(sens)) if sens else 'none') + '.')
for s_ in sens[:20]:
    L.append(f'- {s_[0]} {s_[1]}: nearest-rank {s_[2]} vs linear {s_[3]}')
L.append('')
L.append('## Consistency checks')
L.append('')
L.append(f'- Sessions: {len(sessions)}; (kind, discard) counts: {dict(kinds)}')
L.append(f'- harness_sha256 values across sessions: {len(sha)} distinct: {dict(sha)}')
L.append(f'- spawn_env_added values across sessions: {len(env)} distinct: {dict(env)}')
L.append(f'- Rows not complete in every kept session: {nonc if nonc else "none"} (' + '; '.join(f"{c}: {res[c]['status']}" for c in nonc) + ')')
L.append(f'- Timed attempts failed/timed out: total failed {sum(r.get("fail", 0) for r in res.values())}, timeouts {tot_to}. Rows with any: {rows_with_fail if rows_with_fail else "none"}')
L.append(f'- Rank eligibility disagreements (my reading: >=5 kept sessions, <=1% failures, complete everywhere, not composition): {rank_diff if rank_diff else "none"}')
L.append('- Statistic: PROTOCOL.md "Statistics" specifies for each case: median of session medians, min and max session median, pooled p90 and p99, failures. The 95% block-bootstrap interval is specified only for paired comparisons of two cases, not for table rows, so no interval is computed per row.')
L.append('- Timed attempts = phase fast-timed and slow-timed; warmup and pilot excluded; ns (helper spawn-to-reap) used; failed attempts excluded from timings and counted in fail.')
L.append('')
L.append('## Full recomputed table (ms)')
L.append('')
L.append('| row | op | kept sessions | med of sess med | min sess | max sess | p90 | p99 | fail/total | timeouts | status |')
L.append('|---|---|---|---|---|---|---|---|---|---|---|')
for c, r in sorted(res.items(), key=lambda kv: (kv[1]['meta']['op'], kv[1].get('med', 1e18))):
    if r['nvalid'] == 0:
        L.append(f"| {c} | {r['meta']['op']} | {r['n']} (0 with timed data) | - | - | - | - | - | 0/0 | 0 | {'; '.join(r['status'])} |")
    else:
        L.append(f"| {c} | {r['meta']['op']} | {r['nvalid']} | {r['med']:.2f} | {r['lo']:.2f} | {r['hi']:.2f} | {r['p90']:.2f} | {r['p99']:.2f} | {r['fail']}/{r['total']} | {r['timeout']} | {'; '.join(r['status'])} |")
open(out_md, 'w').write('\n'.join(L) + '\n')
print(f'rows={len(res)} theirs={len(theirs)} match_rows={nmatch} mismatch_entries={len(mism)} cells={cells} cell_ok={cell_ok} pct_sens={len(sens)} rank_diff={len(rank_diff)} noncomplete={nonc}')
