#!/usr/bin/env python3
"""sweep.py <adapter-id> [--max N] [--no-net] [--dry]   -- run one calculator adapter and our model over a case grid.

Case grid (default 120 cases in all, split over the adapter's families, e.g. single / married with children):
  * income levels, log-spaced over the adapter's range;
  * the edges around thresholds, READ FROM THE MODEL'S OWN BRACKETS: the model is run on a coarse grid, a kink is a point where
    the compared tax stops being linear; each kink is located by bisection (about 12 model batches, no network), then the cases
    at 0.99 x, 1.0 x, 1.01 x of the kink and at the kink +- one snap step are added (plus the adapter's own META 'edges').
Both sides run: adapter.run(case) (one polite request per case, cached by sha1 of the calculator inputs under raw/<id>/;
a cached case costs no request) and model.run_cases (bundle XB4-d14e319b7e90, read-only).
Output: diffs/<id>.jsonl  one row per case: id, family, case, calc{code}, model{code}, diff{code}= calc - model, flag{code},
  flagged, model_error, raw_file; first line is {"meta":...} with the kinks. A difference is flagged when
  |calc - model| > max(1 currency unit, 0.5 % of the calculator value).
An answer of 401, 403 or 429, or a page that asks the visitor to prove they are human, stops the sweep and sets the row's
adapter_status accordingly; the host is not asked again here.
Stops after 6 consecutive fetch errors (status 'error'). Does not start when raw exceeds 2 GB.
META 'points': True -> the adapter's own points() are the case grid (no kink search; --max ignored).
CASE KINDS (calc4, 29 Nov): META['case_kind'] (or META['kind'] when it is one of household | company | transfer | supply | vehicle; then META['access']
is the access kind json-api / html-form / js-app) says what a case is. family 'case' dicts carry {"kind": ...} (see model.py) and 'income_key' names the amount
a family may carry its own 'range'. The amount that is swept: company 'profit', transfer 'price' (property) or 'amount' (gift, inheritance), supply 'net', vehicle 'value'. Without META['families'] a default
family per kind is built (default_families). For these kinds the levels are rounded to 2 significant figures (round-number thresholds are hit exactly) and the
model's kinks (rate steps, duty brackets) are still found by bisection from its own output. A heading the model does not compute (model.heading_status =
'not modelled') is never compared as 0: the row says row['model_not_modelled'] = [codes] and, where the calculator gives a non-zero figure,
row['gap_not_modelled'] = [codes]; cluster.py turns those rows into one pattern 'not_modelled:<codes>'.
NEW INPUTS (29 Nov): case kind 'document' (stamp duty on an instrument, swept 'amount', default heading 4400); a family may
sweep a vehicle attribute ('income_key': 'co2GKm' | 'engineCcm' | 'engineKw' | 'fiscalHp' | 'massKg') with 'spacing': 'linear' and gets the
standard band edges STD_EDGES on top of the model's kinks; a family may carry its own 'edges'; 'regions': [..] (with optional 'region_key')
makes one family per region. Families without these keys sweep exactly as before.
--extra (30 Nov): also the adapter's extra_points() (fixed points whose input sits in case['extra'], which model.py turns into case fields);
their rows carry 'extra_point': true and the point's own published figures. Use it once the model reads the input (see inputs/WANTED.tsv).
Named headings (30 Nov): a META['headings'] key 'CODE:Name' or 'CODE:Name1,Name2' (e.g. '1100:OntarioHealthPremium') compares the calculator's
figure with those named model heads only (model.named_value); the adapter's run() outputs use the same key. Use ',' between names, never '+'.
--no-net  use cached responses only (cases not cached are skipped)    --dry  build the grid and run the model only, no calculator request"""
import os, sys, json, math, time, bisect
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import model as M
import net


CASE_KINDS = ('household', 'company', 'transfer', 'supply', 'vehicle', 'document')
AMOUNT_KEY = {'company': 'profit', 'transfer': 'price', 'supply': 'net', 'vehicle': 'value', 'document': 'amount'}
DEFAULT_CODES = {'company': {'1200': 'corporate income tax'}, 'transfer': {'4400': 'stamp / transfer duty'}, 'supply': {'5111': 'VAT'}, 'vehicle': {'5200': 'vehicle tax'},
                 'document': {'4400': 'stamp duty on documents'}}
# (29 Nov 2026): grids for the new inputs. A family may sweep a vehicle attribute instead of an amount ('income_key': 'co2GKm' |
# 'engineCcm' | 'engineKw' | 'fiscalHp' | 'massKg', usually with 'spacing': 'linear'); these band edges (the common statutory bands of the
# calculators in the registry: UK VED / IE / DE / DK / PT CO2 bands, engine-size bands of KR / JP / TW / CH, kW bands of HU / AT / IT, French
# fiscal-hp classes) are then added to the model's own kinks, so a band the model lacks is still hit. Only families that sweep these keys use them.
STD_EDGES = {'co2GKm': [1, 50, 51, 75, 76, 90, 91, 95, 100, 101, 110, 111, 120, 130, 131, 140, 150, 151, 155, 170, 171, 180, 190, 191, 200, 225, 226, 250, 255],
             'engineCcm': [125, 250, 800, 1000, 1001, 1400, 1500, 1549, 1550, 1600, 1601, 2000, 2001, 2500, 3000, 3500, 4000, 4500, 6000],
             'engineKw': [40, 41, 60, 61, 80, 81, 100, 101, 120, 121, 185],
             'fiscalHp': [4, 5, 6, 7, 8, 10, 11, 15, 16, 20, 21, 25],
             'massKg': [500, 600, 900, 1000, 1500, 1600, 2000, 2500, 3000, 3500]}
# documents: amounts around common stamp-duty thresholds (JP 1万/5万/100万/500万/1000万 ... yen bands are found by the kink search when modelled)


def levels_of(lo, hi, n, fam):
    """n grid levels over [lo, hi]: log-spaced (default, as before) or linear (family 'spacing': 'linear', for attributes such as CO2 g/km)"""
    if fam.get('spacing') == 'linear':
        return [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    return [lo * (hi / lo) ** (i / (n - 1)) for i in range(n)]


def expand_regions(fams):
    """a family with 'regions': [..] becomes one family per region (name_<region>, case region set; 'region_key' names the case field,
    default 'region': a purchase's region on a transfer, the vehicle's on a vehicle, the residence on a household or document case)"""
    out = []
    for f in fams:
        if not f.get('regions'): out.append(f); continue
        rk = f.get('region_key', 'region')
        for rg in f['regions']:
            g = {k: v for k, v in f.items() if k not in ('regions', 'region_key')}
            g['name'] = '%s_%s' % (f['name'], rg); g['case'] = dict(f['case'], **{rk: rg}); out.append(g)
    return out


def case_kind_of(META):
    k = META.get('case_kind') or META.get('kind')
    return k if k in CASE_KINDS else 'household'


def default_families(kind):
    """a family per kind when the adapter names none (an adapter normally lists its own, with the flags it can feed)"""
    if kind == 'company': return [{'name': 'company', 'income_key': 'profit', 'case': {'kind': 'company', 'turnover_mult': 5}}]
    if kind == 'transfer': return [{'name': 'property', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property'}}]
    if kind == 'supply': return [{'name': 'sale', 'income_key': 'net', 'case': {'kind': 'supply'}}]
    if kind == 'vehicle': return [{'name': 'vehicle', 'income_key': 'value', 'case': {'kind': 'vehicle'}}]
    if kind == 'document': return [{'name': 'contract', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'contract'}}]
    return None


def nice(x, kind):
    """household: x unchanged; other kinds: x rounded to 2 significant figures"""
    if kind == 'household' or x <= 0: return x
    e = 10 ** max(0, int(math.floor(math.log10(x))) - 1)
    return round(x / e) * e


def fsum(res, codes):
    if 'error' in res: return float('nan')
    if 'status' in res: return sum((M.heading_status(res, c)[1] or 0) for c in codes)   # non-household kinds: by_oecd, 5110 = 5111
    h = heads_by_code(res['heads'])
    return sum(((M.named_value(res, c) or 0) if ':' in c else h.get(c, 0)) for c in codes)   # @state None = no state head   # 30 Nov: 'CODE:Name' = a named model head


def model_value(mr, k, h):
    """the model's figure for heading key k: a plain OECD code as before; 'CODE:Name[,Name2]' = those named heads (30 Nov)"""
    if 'status' in mr: return M.heading_status(mr, k)[1]
    return M.named_value(mr, k) if ':' in k else h.get(k, 0)


def find_kinks(cc, year, fam, META, snap, maxk=12):
    codes = list(META['headings'])
    lo, hi = fam.get('range', META['range'])
    key = fam['income_key']

    def F(xs):
        rs = M.run_cases(cc, year, [dict(fam['case'], **{key: x}) for x in xs])
        return [fsum(r, codes) for r in rs]
    n = 56
    xs = sorted({snap(x) for x in levels_of(lo, hi, n, fam)})
    ys = F(xs)
    cand = []
    for i in range(1, len(xs) - 1):
        if any(math.isnan(v) for v in ys[i - 1:i + 2]): continue
        t = (xs[i] - xs[i - 1]) / (xs[i + 1] - xs[i - 1])
        dev = ys[i] - (ys[i - 1] + t * (ys[i + 1] - ys[i - 1]))
        tol = max(3.0, 0.0004 * abs(ys[i]))
        if abs(dev) > tol: cand.append((abs(dev) / (abs(ys[i]) + 1), xs[i - 1], xs[i + 1]))
    # merge overlapping candidate windows, keep the strongest
    cand.sort(key=lambda c: c[1]); merged = []
    for c in cand:
        if merged and c[1] < merged[-1][2]:
            merged[-1] = (max(c[0], merged[-1][0]), merged[-1][1], max(merged[-1][2], c[2]))
        else: merged.append(c)
    merged = sorted(merged, key=lambda c: -c[0])[:maxk]
    act = [[a, b] for _, a, b in merged]
    for _ in range(14):
        pts = []
        for a, b in act:
            m = snap((a + b) / 2)
            pts += [a, snap((a + m) / 2), m, snap((m + b) / 2), b]
        if not pts or all(b - a <= 2 * META.get('step', 1) for a, b in act): break
        ys2 = dict(zip(pts, F(pts)))
        nxt = []
        for a, b in act:
            m = snap((a + b) / 2); ql, qr = snap((a + m) / 2), snap((m + b) / 2)
            if b - a <= 2 * META.get('step', 1): nxt.append([a, b]); continue
            def dv(p, q, r):   # deviation of r's value from the chord p-q
                if q == p: return 0
                t = (r - p) / (q - p); return ys2[r] - (ys2[p] + t * (ys2[q] - ys2[p]))
            dl = abs(dv(a, m, ql)); dr = abs(dv(m, b, qr)); tol = max(2.5, 0.0003 * abs(ys2[m]))
            if dl > tol or dr > tol: nxt.append([a, m] if dl >= dr else [m, b])
            else: nxt.append([a, b][:0] or [m, m])   # kink exactly at the midpoint
        act = nxt
    return sorted({snap((a + b) / 2) for a, b in act})


def build_cases(cc, year, META, snap, total):
    kind = case_kind_of(META)
    fams = META.get('families') or default_families(kind); per = max(8, total // len(fams)); out = []
    for fam in fams:
        lo, hi = fam.get('range', META['range']); key = fam['income_key']; step = META.get('step', 1)
        kinks = find_kinks(cc, year, fam, META, snap)
        edges = sorted(set(kinks) | {snap(e) for e in META.get('edges', [])} | {snap(e) for e in fam.get('edges', []) + STD_EDGES.get(key, [])})
        pts = set()
        for e in edges:
            for v in (e * 0.99, e, e * 1.01, e - step, e + step): pts.add(snap(v))
        pts = sorted(p for p in pts if lo <= p <= hi)
        pts = pts[: max(10, per - 14)] if len(pts) > per - 14 else pts
        n_lv = max(14, per - len(pts))
        lv = {snap(nice(x, kind)) for x in levels_of(lo, hi, n_lv, fam)}
        for x in sorted(set(pts) | lv):
            out.append({'family': fam['name'], 'case': dict(fam['case'], **{key: x}), 'amount': x, 'edges': edges})
    return out


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    aid = a[0]; total = int(a[a.index('--max') + 1]) if '--max' in a else 120
    nonet, dry = '--no-net' in a, '--dry' in a
    t0 = time.time()
    if raw_bytes() > RAW_CAP_BYTES: print('raw/ over 2 GB: refusing to sweep'); return 4
    ad = load_adapter(aid); META = ad.META; cc = META['country']; year = META['model_year']
    kind = case_kind_of(META)
    if kind != 'household' and 'families' not in META: META['families'] = default_families(kind)
    if any(f.get('regions') for f in META.get('families') or []): META['families'] = expand_regions(META['families'])   # region lists
    if kind != 'household' and 'headings' not in META: META['headings'] = DEFAULT_CODES[kind]
    os.makedirs(DIFFS, exist_ok=True)
    cases = ad.points() if META.get('points') else build_cases(cc, year, META, ad.snap, total)   # 'points': the source's own fixed points (e.g. OECD Taxing Wages)
    if '--extra' in a and hasattr(ad, 'extra_points'):   # 30 Nov: also the points that need an input (case['extra']), once the model has it
        cases = list(cases) + [dict(p, extra_point=True) for p in ad.extra_points()]
    mres = M.run_cases(cc, year, [c['case'] for c in cases])
    codes = list(META['headings'])
    rows, nreq, errs, consec, status = [], 0, 0, 0, 'ready'
    for i, (c, mr) in enumerate(zip(cases, mres)):
        row = {'id': '%s-%03d' % (aid, i), 'family': c['family'], 'case': c['case'], 'amount': c['amount'],
               'region': bisect.bisect_right(c['edges'], c['amount']), 'currency': mr.get('currency') or META.get('currency')}
        if 'error' in mr: row['model_error'] = mr['error']
        else:
            h = heads_by_code(mr['heads'])
            nm = [k for k in codes if ('status' in mr and M.heading_status(mr, k)[0] == 'not modelled')
                  or (':' in k and k.split(':', 1)[1].strip() == '@state' and M.named_value(mr, k) is None)]   # never read as 0; @state: no state head
            row['model'] = {k: model_value(mr, k, h) for k in codes if k not in nm}
            row['model_all'] = h
            if nm: row['model_not_modelled'] = nm
            row['model_notes'] = mr.get('unsupported', [])
        if c.get('extra_point'):   # a published extra point carries its own figures (adapters/_fixed.pt outputs)
            row['extra_point'] = True; row['calc'] = dict(c.get('outputs') or {}); row['raw_file'] = 'extra_points'
        elif not dry:
            try:
                net.NONET = nonet
                r = ad.run(c['case'])
                row['calc'] = r['outputs']; row['raw_file'] = os.path.basename(r['raw_file']); consec = 0
            except net.Refused as e:
                status = 'refused'; row['calc_error'] = 'REFUSED: %s' % e; rows.append(row); break
            except net.FetchError as e:
                if nonet and 'no-net' in str(e): rows.append(row); continue
                errs += 1; consec += 1; row['calc_error'] = str(e)[:160]
                if consec >= 6: status = 'error'; rows.append(row); break
            except Exception as e:
                errs += 1; consec += 1; row['calc_error'] = str(e)[:160]
                if consec >= 6: status = 'error'; rows.append(row); break
        if 'calc' in row and 'model' in row:
            row['diff'], row['flag'] = {}, {}
            gap = [k for k in row.get('model_not_modelled', []) if row['calc'].get(k)]
            if gap: row['gap_not_modelled'] = gap
            for k in codes:
                if k in row['calc'] and k in row['model']:
                    d = row['calc'][k] - row['model'][k]
                    row['diff'][k] = round(d, 2); row['flag'][k] = abs(d) > max(1.0, 0.005 * abs(row['calc'][k]))
            row['flagged'] = any(row['flag'].values())
        rows.append(row)
    meta = {'meta': {'id': aid, 'case_kind': kind, 'country': cc, 'tax_year': META['tax_year'], 'model_year': year, 'bundle': M.BUNDLE, 'swept_at': now(),
                     'edges': {f['name']: sorted({e for c in cases if c['family'] == f['name'] for e in c['edges']}) for f in META['families']},
                     'status': status, 'seconds': round(time.time() - t0)}}
    with open('%s/%s.jsonl' % (DIFFS, aid), 'w') as f:
        f.write(json.dumps(meta) + '\n')
        for r in rows: f.write(json.dumps(r) + '\n')
    comp = [r for r in rows if 'diff' in r]; fl = [r for r in comp if r['flagged']]
    nmr = [r for r in rows if r.get('gap_not_modelled')]
    update_registry(aid, adapter_status=status if status != 'ready' else ('ready' if not dry else 'ready'), last_sweep=now()[:10])
    print('%s: cases %d, compared %d, flagged %d, model errors %d, calculator errors %d, status %s, %d s%s'
          % (aid, len(rows), len(comp), len(fl), sum('model_error' in r for r in rows), errs, status, time.time() - t0,
             ('; kind %s, not modelled on %d rows (%s)' % (kind, len(nmr), ','.join(sorted({k for r in nmr for k in r['gap_not_modelled']})))) if kind != 'household' or nmr else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
