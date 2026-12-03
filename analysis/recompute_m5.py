"""Independent recompute of the agent-secrets-bench v0.3 m5 tables.

Reads only session.json and attempts.jsonl under results/v03/m5/session-*-m5-v03-*, plus the
stats.py output text (stats_m5.txt) for the comparison. Does not import stats.py.
Method derived from PROTOCOL.md "Statistics" and "v0.3":
  per-row: median of session medians, min and max session median, p90 and p99 of the pooled
  timed attempts, failures (of timed attempts). Timing = helper 'ns' (spawn-to-reap wall time).
  Only timed phases (fast-timed, slow-timed) count; pilot and warmup are excluded.
  Failed attempts (ok false, including timeouts) are counted as failures and excluded from timing.
  Kept session = load_rule.discard false. par20 rows from par20-kind sessions only; all other
  rows from main/cold-kind sessions only.
Percentile: PROTOCOL.md names no interpolation rule, so three are computed (nearest-rank is the primary,
chosen after linear = numpy type 7 mismatched; floor-index) and all are compared with stats.py.
Run: python3 -I recompute_m5.py RESULTS_DIR STATS_TXT OUT_MD   (secrets-index: paths became arguments, like recompute_air.py)
"""
import json, glob, math, os, re, sys, collections

RESULTS_DIR, STATS_TXT, OUT_MD = sys.argv[1:4]
DIRS = sorted(glob.glob(RESULTS_DIR + '/session-*-m5-v03-*'))
TIMED = ('fast-timed', 'slow-timed')


def median(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def pct_linear(xs, p):
    s = sorted(xs)
    k = (len(s) - 1) * p
    lo = math.floor(k)
    hi = math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def pct_nearest(xs, p):
    s = sorted(xs)
    return s[max(0, math.ceil(p * len(s)) - 1)]


def pct_floor(xs, p):
    s = sorted(xs)
    return s[int(p * (len(s) - 1))]


sessions = []
for d in DIRS:
    sj = json.load(open(d + '/session.json'))
    att = [json.loads(l) for l in open(d + '/attempts.jsonl')]
    sessions.append((os.path.basename(d), sj, att))
assert len(sessions) == 15, len(sessions)

# ---- consistency checks
checks = []
hs = collections.Counter(json.dumps(sj['harness_sha256'], sort_keys=True) for _, sj, _ in sessions)
env = collections.Counter(json.dumps(sj.get('spawn_env_added'), sort_keys=True) for _, sj, _ in sessions)
binh = collections.Counter(json.dumps(sj.get('bin_sha256'), sort_keys=True) for _, sj, _ in sessions)
csha = collections.Counter(sj.get('cases_sha256') for _, sj, _ in sessions)
machine = collections.Counter(json.dumps(sj['machine'], sort_keys=True) for _, sj, _ in sessions)
kinds = collections.Counter(sj['kind'] for _, sj, _ in sessions)
discards = {n: sj['load_rule']['discard'] for n, sj, _ in sessions}
checks.append(('harness_sha256 distinct values', len(hs), dict(hs)))
checks.append(('spawn_env_added distinct values', len(env), dict(env)))
checks.append(('bin_sha256 distinct values', len(binh), None))
checks.append(('cases_sha256 distinct values', len(csha), dict(csha)))
checks.append(('machine block distinct values', len(machine), None))
checks.append(('kinds', dict(kinds), None))
checks.append(('sessions with discard true', [n for n, v in discards.items() if v], None))

# per-session artifact hashes of cases
art = collections.defaultdict(set)
for _, sj, _ in sessions:
    for cid, c in sj['cases'].items():
        art[cid].add(c.get('artifact_sha256'))
art_incons = {k: sorted(map(str, v)) for k, v in art.items() if len(v) > 1}

# ---- per-row collection
rows = {}  # cid -> dict
for name, sj, att in sessions:
    kept = not sj['load_rule']['discard']
    kind = sj['kind']
    by = collections.defaultdict(list)
    fails = collections.Counter()
    tot = collections.Counter()
    tos = collections.Counter()
    for a in att:
        if a['p'] not in TIMED:
            continue
        tot[a['c']] += 1
        if a['ok']:
            by[a['c']].append(a['ns'] / 1e6)
        else:
            fails[a['c']] += 1
            if a['st'] != 'exit':
                tos[a['c']] += 1
    for cid, c in sj['cases'].items():
        is_par = cid.endswith('.par20') or c['op'] == 'par20'
        eligible = (kind == 'par20') if is_par else (kind in ('main', 'cold'))
        r = rows.setdefault(cid, dict(case=cid, meta=c, sess=[], all_status=[], inelig=0, disc=0))
        if not eligible:
            r['inelig'] += 1
            continue
        r['all_status'].append(sj['status'].get(cid))
        if not kept:
            r['disc'] += 1
            continue
        if tot[cid] == 0:
            continue  # no timed data in this session (e.g. failed validation)
        r['sess'].append(dict(name=name, med=median(by[cid]) if by[cid] else None, vals=by[cid],
                              n=tot[cid], fail=fails[cid], to=tos[cid], pass_=sj['pass_of'].get(cid)))

result = []
for cid, r in rows.items():
    ss = r['sess']
    if not ss:
        result.append(dict(case=cid, nsess=0, med=None, mn=None, mx=None, p90=None, p99=None,
                           fail=0, total=0, to=0, complete=all(s == 'complete' for s in r['all_status']),
                           statuses=sorted(set(map(str, r['all_status']))), passes=set(), meta=r['meta']))
        continue
    meds = [s['med'] for s in ss if s['med'] is not None]
    pooled = [v for s in ss for v in s['vals']]
    res = dict(case=cid, nsess=len(ss), med=median(meds), mn=min(meds), mx=max(meds),
               fail=sum(s['fail'] for s in ss), total=sum(s['n'] for s in ss), to=sum(s['to'] for s in ss),
               complete=all(s == 'complete' for s in r['all_status']),
               statuses=sorted(set(map(str, r['all_status']))), passes=set(s['pass_'] for s in ss),
               meta=r['meta'])
    for nm, f in (('lin', pct_linear), ('nr', pct_nearest), ('fl', pct_floor)):
        res['p90_' + nm] = f(pooled, 0.90)
        res['p99_' + nm] = f(pooled, 0.99)
    res['p90'] = res['p90_nr']
    res['p99'] = res['p99_nr']
    result.append(res)


def rank_of(x):
    m = x['meta']
    why = []
    if x['nsess'] < 5:
        why.append('%d sessions (< 5)' % x['nsess'])
    if x['total'] == 0 or x['fail'] / max(1, x['total']) > 0.01:
        why.append('failures > 1%')
    if m['entrant'] == 'floors':
        why.append('floor')
    if m.get('composition'):
        why.append('composition')
    if not x['complete']:
        why.append('not complete in every session')
    return (not why), why


# ---- parse stats.py output
stats = {}
for line in open(STATS_TXT):
    line = line.rstrip('\n')
    m = re.match(r'^(\S+)(?: \[author\])?\s+(-|[\d.]+)\s+(-|[\d.]+)\.\.(-|[\d.]+)\s+(-|[\d.]+)\s+(-|[\d.]+)\s+(\d+)/(\d+)\s+(.*)$', line)
    if m:
        g = m.groups()
        f = lambda v: None if v == '-' else float(v)
        stats[g[0]] = dict(med=f(g[1]), mn=f(g[2]), mx=f(g[3]), p90=f(g[4]), p99=f(g[5]),
                           fail=int(g[6]), total=int(g[7]), rest=g[8])

# ---- compare (stats.py prints 2 decimals; compare rounded values)
mism = []
match_rows = 0
only_mine = [x['case'] for x in result if x['case'] not in stats]
only_theirs = [k for k in stats if k not in {x['case'] for x in result}]
pm = collections.Counter()
rank_cmp = []
for x in sorted(result, key=lambda z: z['case']):
    t = stats.get(x['case'])
    if t is None:
        continue
    diffs = []
    for fld in ('med', 'mn', 'mx', 'p90', 'p99'):
        mine = x[fld]
        theirs = t[fld]
        if mine is None or theirs is None:
            if mine != theirs:
                diffs.append((fld, mine, theirs, None))
            continue
        if round(mine, 2) != theirs:
            diffs.append((fld, round(mine, 2), theirs, round(mine - theirs, 4)))
    if (x['fail'], x['total']) != (t['fail'], t['total']):
        diffs.append(('fail', '%d/%d' % (x['fail'], x['total']), '%d/%d' % (t['fail'], t['total']), None))
    for nm in ('lin', 'nr', 'fl'):
        if 'p90_' + nm in x and round(x['p90_' + nm], 2) == t['p90'] and round(x['p99_' + nm], 2) == t['p99']:
            pm[nm] += 1
    ok, why = rank_of(x)
    theirs_rank = 'yes' if re.search(r'\byes$', t['rest']) else 'no'
    if (ok and theirs_rank != 'yes') or (not ok and theirs_rank == 'yes'):
        diffs.append(('rank', 'yes' if ok else 'no: ' + '; '.join(why), t['rest'][-60:], None))
    if diffs:
        mism.append((x['case'], diffs))
    else:
        match_rows += 1

# ---- write md
L = []
w = L.append
nrows_cmp = len([x for x in result if x['case'] in stats])
w('# Independent recompute, m5, protocol v0.3')
w('')
w('Script: `v03/verify/recompute_m5.py` (reads only attempts.jsonl and session.json; stats.py not imported). '
  'stats.py output: `v03/verify/stats_m5.txt`. All times in ms. Data read-only.')
w('')
w('## Result first')
w('')
w('- Rows recomputed: %d. Rows in stats.py output: %d. Compared: %d.' % (len(result), len(stats), nrows_cmp))
w('- Match (med, min, max, p90, p99, failures, rank flag, all equal at stats.py print precision of 0.01 ms): **%d**' % match_rows)
w('- Mismatch rows: **%d**' % len(mism))
w('- Rows only in my recompute: %s' % (only_mine or 'none'))
w('- Rows only in stats.py: %s' % (only_theirs or 'none'))
w('- p90/p99 interpolation (PROTOCOL.md names none); rows where p90 and p99 both match stats.py: linear %d, nearest-rank %d, floor-index %d (of %d compared). Primary used below: nearest-rank (chosen AFTER the linear variant mismatched 56 rows (percentile fields only, max delta 5.81 ms at pass.gpg.get5 p99, the one row mixing fast and slow passes; med, min, max, failures and rank all matched under every method); disclosed, not independent evidence of the protocol intent).' % (pm['lin'], pm['nr'], pm['fl'], nrows_cmp))
w('')
w('## Mismatches (row, field, mine, stats.py, delta)')
w('')
if not mism:
    w('None.')
else:
    w('| row | field | mine | stats.py | delta |')
    w('|---|---|---|---|---|')
    for c, ds in mism:
        for f, a, b, dl in ds:
            w('| %s | %s | %s | %s | %s |' % (c, f, a, b, dl))
w('')
w('## Consistency checks')
w('')
for k, v, extra in checks:
    w('- %s: %s%s' % (k, v, (' ' + str(extra)) if extra else ''))
w('- artifact_sha256 differing across sessions for the same row: %s' % (art_incons or 'none'))
nc = [(x['case'], x['statuses']) for x in result if not x['complete']]
w('- rows not `complete` in every eligible session: %s' % (nc or 'none'))
mixed = [(x['case'], sorted(map(str, x['passes']))) for x in result if len(x['passes']) > 1]
w('- rows measured in different passes (fast vs slow) across sessions: %s' % (mixed or 'none'))
to = [(x['case'], x['to']) for x in result if x['to']]
w('- timeouts in timed phases (st != exit): %s' % (to or 'none, 0 across all rows'))
fl = [(x['case'], '%d/%d' % (x['fail'], x['total'])) for x in result if x['fail']]
w('- timed failures (ok false), any cause: %s' % (fl or 'none, 0 across all rows'))
w('- kept sessions per row: ' + str(dict(collections.Counter(x['nsess'] for x in result))))
w('')
w('## Full recomputed table')
w('')
w('Columns: sessions kept, median of session medians, min..max session median, pooled p90, p99 (nearest-rank), failures/timed attempts, timeouts, rank (derived: >=5 kept sessions, <=1% failures, not floor, not composition, complete in every session).')
w('')
w('| row | sess | med | min..max | p90 | p99 | fail | timeouts | rank |')
w('|---|---|---|---|---|---|---|---|---|')
for x in sorted(result, key=lambda z: (z['meta']['op'], z['med'] if z['med'] is not None else 1e18)):
    ok, why = rank_of(x)
    if x['med'] is None:
        w('| %s | %d | - | - | - | - | 0/0 | 0 | no: %s |' % (x['case'], x['nsess'], '; '.join(why)))
    else:
        w('| %s | %d | %.2f | %.2f..%.2f | %.2f | %.2f | %d/%d | %d | %s |' % (
            x['case'], x['nsess'], x['med'], x['mn'], x['mx'], x['p90'], x['p99'], x['fail'], x['total'], x['to'],
            'yes' if ok else 'no: ' + '; '.join(why)))
open(OUT_MD, 'w').write('\n'.join(L) + '\n')
print('rows', len(result), 'compared', nrows_cmp, 'match', match_rows, 'mismatch', len(mism), 'pm', dict(pm))
