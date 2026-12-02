#!/usr/bin/env python3
"""cluster.py [<adapter-id> ...]   -- group each calculator's flagged differences into patterns; write queue.tsv.

For every diffs/<id>.jsonl (all of them when no id is given) the flagged rows are grouped by
  (family, headings that differ, sign of each, threshold region)   region = the interval between two of the model's kinks;
Rows whose heading the model does not compute (row['gap_not_modelled']) form their own pattern 'not_modelled:<codes>' (calc4).
then each group gets a SHAPE from its own rows:
  offset   the difference is nearly constant            (spread of diff < 15 % of its mean size)
  rate     the difference is proportional to the amount (spread of diff/amount < 15 % of its mean)
  step     none of these, a piece that jumps or changes sign inside the region
and a size BUCKET (relative to the calculator value: <1 %, <5 %, <20 %, >=20 %; and the unit size 1/10/100/1000+).
Regions with the same (family, headings, signs, shape, relative size) are merged into one pattern (the same rule showing in several regions). One queue row per pattern:
the representative is the median-amount case; group_size counts all cases in the pattern. A model error row (the model
returned no figure) is its own pattern 'model_no_output'. Existing rows keep their status/pack (so a judged pattern stays judged).
queue.tsv columns: id, pattern, country, tax_year, headings, sign, shape, bucket, region, group_size, rep_case, rep_diff, status, pack"""
import os, sys, json, glob, statistics
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *


def shape_of(rows, codes):
    ds = []
    for r in rows:
        d = sum(r['diff'][c] for c in codes if c in r['diff'])
        ds.append((r['amount'], d))
    if len(ds) < 3: return 'single' if len(ds) == 1 else 'offset'
    dv = [d for _, d in ds]; m = statistics.mean(dv)
    cvd = statistics.pstdev(dv) / abs(m) if m else 9
    rv = [d / a for a, d in ds if a]; mr = statistics.mean(rv)
    cvr = statistics.pstdev(rv) / abs(mr) if mr else 9
    if cvd < 0.15 and cvd <= cvr: return 'offset'
    if cvr < 0.15: return 'rate'
    return 'step'


def bucket_of(rows, codes):
    rel, ab = [], []
    for r in rows:
        for c in codes:
            if r['flag'].get(c):
                ab.append(abs(r['diff'][c])); rel.append(abs(r['diff'][c]) / max(1.0, abs(r['calc'][c])))
    mr = statistics.median(rel); ma = statistics.median(ab)
    rb = '<1%' if mr < .01 else '<5%' if mr < .05 else '<20%' if mr < .2 else '>=20%'
    ub = '1' if ma < 10 else '10' if ma < 100 else '100' if ma < 1000 else '1000+'
    return '%s/%s' % (rb, ub)


def cluster(aid):
    path = '%s/%s.jsonl' % (DIFFS, aid)
    if not os.path.exists(path): return []
    lines = [json.loads(l) for l in open(path)]
    meta, rows = lines[0]['meta'], lines[1:]
    out = []
    flagged = [r for r in rows if r.get('flagged')]
    errs = [r for r in rows if 'model_error' in r]
    groups = {}
    for r in flagged:
        codes = tuple(sorted(c for c, f in r['flag'].items() if f))
        sign = ''.join('+' if r['diff'][c] > 0 else '-' for c in codes)
        groups.setdefault((r['family'], codes, sign, r['region']), []).append(r)
    cells = []
    for (fam, codes, sign, reg), rs in groups.items():
        cells.append({'fam': fam, 'codes': codes, 'sign': sign, 'reg': reg, 'rows': rs,
                      'shape': shape_of(rs, codes), 'bucket': bucket_of(rs, codes)})
    cells.sort(key=lambda c: (c['fam'], c['codes'], c['sign'], c['shape'], c['bucket'].split('/')[0], c['reg']))
    merged = {}
    for c in cells:   # the same rule showing again in another region is the same pattern
        k = (c['fam'], c['codes'], c['sign'], c['shape'], c['bucket'].split('/')[0])
        m = merged.setdefault(k, {'k': k, 'rows': [], 'regs': []}); m['rows'] += c['rows']; m['regs'].append(c['reg'])
    merged = sorted(merged.values(), key=lambda m: -len(m['rows']))
    n = 0
    for m in merged:
        fam, codes, sign, shape, _ = m['k']
        rs = sorted(m['rows'], key=lambda r: r['amount']); rep = rs[len(rs) // 2]; bucket = bucket_of(rs, codes)
        regs = sorted(set(m['regs'])); rr, st = [], regs[0]
        for x, y in zip(regs, regs[1:] + [None]):
            if y != x + 1: rr.append('%d' % st if st == x else '%d-%d' % (st, x)); st = y
        n += 1
        out.append({'id': aid, 'pattern': 'P%02d' % n, 'country': meta['country'], 'tax_year': meta['tax_year'],
                    'headings': '+'.join(codes), 'sign': sign, 'shape': shape, 'bucket': bucket,
                    'region': '%s:%s' % (fam, ','.join(rr)), 'group_size': len(rs),
                    'rep_case': json.dumps({'family': fam, 'case': rep['case'], 'row': rep['id']}, separators=(',', ':')),
                    'rep_diff': json.dumps(rep['diff'], separators=(',', ':')), 'status': 'open', 'pack': ''})
    # calc4: a heading the model does not compute while the calculator gives a figure: one pattern per set of codes (a model gap, never a 0)
    gaps = {}
    for r in rows:
        if r.get('gap_not_modelled'): gaps.setdefault((r['family'], tuple(sorted(r['gap_not_modelled']))), []).append(r)
    for (fam, codes), rs in sorted(gaps.items(), key=lambda kv: -len(kv[1])):
        n += 1; rs = sorted(rs, key=lambda r: r['amount']); rep = rs[len(rs) // 2]
        out.append({'id': aid, 'pattern': 'P%02d' % n, 'country': meta['country'], 'tax_year': meta['tax_year'],
                    'headings': 'not_modelled:' + '+'.join(codes), 'sign': '', 'shape': 'none', 'bucket': '',
                    'region': '%s:all' % fam, 'group_size': len(rs),
                    'rep_case': json.dumps({'family': fam, 'case': rep['case'], 'row': rep['id']}, separators=(',', ':')),
                    'rep_diff': json.dumps({'calc': {c: rep['calc'][c] for c in codes}, 'model': 'not modelled'}, separators=(',', ':')), 'status': 'open', 'pack': ''})
    if errs:
        n += 1; rep = errs[len(errs) // 2]
        out.append({'id': aid, 'pattern': 'P%02d' % n, 'country': meta['country'], 'tax_year': meta['tax_year'], 'headings': 'model_no_output',
                    'sign': '', 'shape': 'none', 'bucket': '', 'region': 'all', 'group_size': len(errs),
                    'rep_case': json.dumps({'family': rep['family'], 'case': rep['case'], 'row': rep['id']}, separators=(',', ':')),
                    'rep_diff': json.dumps({'model_error': rep['model_error']}), 'status': 'open', 'pack': ''})
    return out


def main(a):
    if a and a[0] in ('-h', '--help'): print(__doc__); return 0
    ids = a or sorted(os.path.basename(p)[:-6] for p in glob.glob(DIFFS + '/*.jsonl'))
    import fcntl as _f  # 30 Nov 05:35: the queue lock queue.py uses, so parallel cluster/pack/judge writes cannot clobber queue.tsv
    _lk = os.open(CALC + '/cache/queue.lock', os.O_RDWR | os.O_CREAT); _f.flock(_lk, _f.LOCK_EX)
    old = {(r['id'], r['pattern']): r for r in read_tsv(QUEUE)}
    keep = [r for r in read_tsv(QUEUE) if r['id'] not in ids]
    new = []
    for i in ids:
        for r in cluster(i):
            o = old.get((r['id'], r['pattern']))
            if o and o['status'] != 'open' and o['rep_case'] == r['rep_case']: r['status'], r['pack'] = o['status'], o['pack']
            new.append(r)
    # 29 Nov 23:15: keep the last 3 queues (a full re-cluster resets verdicts whose representative case changed)
    import shutil, time as _t
    shutil.copy2(QUEUE, QUEUE + '.prev_' + _t.strftime('%H%M', _t.gmtime()))
    for f in sorted(glob.glob(QUEUE + '.prev_*'))[:-3]: os.remove(f)
    write_tsv(QUEUE, Q_COLS, keep + new)
    for i in ids:
        rows = [r for r in new if r['id'] == i]
        if not os.path.exists('%s/%s.jsonl' % (DIFFS, i)): continue   # 30 Nov 18:10: a ready adapter not swept yet crashed the summary
        d = [json.loads(l) for l in open('%s/%s.jsonl' % (DIFFS, i))][1:]
        print('%s: %d cases, %d flagged -> %d patterns (largest %d)' % (i, len(d), sum(1 for r in d if r.get('flagged')), len(rows),
              max([int(r['group_size']) for r in rows] or [0])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
