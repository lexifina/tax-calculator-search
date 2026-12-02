#!/usr/bin/env python3
"""check.py -- recompute every headline figure from this repository's own data and compare with EXPECTED.json.

    python check.py            recompute, compare, exit 1 on any difference
    python check.py --write    write the recomputed figures to EXPECTED.json (maintainers only)
    python check.py --quick    skip the file-hash checks of raw_cache/ and statutes/

Needs Python 3.9+ and nothing else. No network, no model. See REPRODUCE.md for what each figure means."""
import collections, csv, glob, gzip, hashlib, importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
csv.field_size_limit(10 ** 9)


def tsv(p):
    with open(p, encoding='utf-8', errors='replace', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def jsonl(p):
    out = []
    for l in open(p, encoding='utf-8', errors='replace'):
        if l.strip():
            try: out.append(json.loads(l))
            except Exception: pass
    return out


def sha256(p, gz=False):
    h = hashlib.sha256()
    with (gzip.open(p, 'rb') if gz else open(p, 'rb')) as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def norm_url(u):
    return re.sub(r'^https?://(www\.)?', '', (u or '').strip().lower()).rstrip('/')


OUT = collections.OrderedDict()

# ---------------------------------------------------------------- 1 registry
REG = tsv('registry/registry.tsv')
GB = lambda c: 'GB' if c == 'UK' else c       # the United Kingdom was recorded under both codes; counted once, as GB
OUT['registry'] = {'rows': len(REG), 'country_codes': len({GB(r['country']) for r in REG}),
                   'distinct_urls': len({norm_url(r['url']) for r in REG if (r['url'] or '').strip()}),
                   'rows_by_adapter_status': dict(collections.Counter(r['adapter_status'] for r in REG).most_common())}

# ---------------------------------------------------------------- 2 difference patterns (queue)
Q = tsv('data/queue.tsv')
qs = collections.Counter(r.get('status', '') for r in Q)
OUT['patterns'] = {'patterns': len(Q), 'adapters_with_a_pattern': len({r['id'] for r in Q}), 'differing_cases_in_patterns': sum(int(r.get('group_size') or 0) for r in Q),
                   'by_latest_verdict': dict(qs.most_common()), 'judged': sum(qs.get(k, 0) for k in ('confirmed', 'withdrawn', 'model_error', 'not_verified')),
                   'held_not_judged': qs.get('held', 0)}

# ---------------------------------------------------------------- 3 mistakes (findings/)
RUNGS = [('confirmed', 'confirmed'), ('audited by a senior', 'senior_audited'), ('second-checked', 'second_checked'), ('raw', 'found_unchecked')]
# A record on the lowest rung ('raw': one reviewer's verdict only) is an open mistake only if that verdict says the calculator is wrong.
# The other two kinds are kept in their own files and are NOT counted as open mistakes:
#   findings/model_errors.jsonl  the reviewer put the difference down to the Lean model, not the calculator
#   findings/unsettled.jsonl     the reviewer could not settle it (not verified, unclear, or no verdict text)
NOT_OPEN = [('model_error', 'model_errors'), ('not_settled', 'unsettled')]
PIPE = re.compile(r'^CALC-([A-Z]{2})-(.+)-(P\d+)$')
pipe = lambda d: bool(PIPE.match(str(d.get('id', ''))) or str(d.get('id', '')).startswith('CALC-'))


def raw_kind(d):
    if not pipe(d): return 'calculator_wrong'       # the earlier per-record reviews only recorded calculator-wrong claims
    t = ((d.get('source_status') or [''])[-1]).lower()
    m = re.search(r'model[_ ]error|not[_ ]verified|unclear|confirmed', t)
    return {'model_error': 'model_error', 'model error': 'model_error', 'confirmed': 'calculator_wrong'}.get(m.group(0), 'not_settled') if m else 'not_settled'


REC = []; SIDE = {}
for st, fn in RUNGS:
    for d in jsonl('findings/%s.jsonl' % fn):
        assert d['status'] == st, (fn, d['id'])
        if st == 'raw': assert raw_kind(d) == 'calculator_wrong', (fn, d['id'])
        REC.append(d)
for kind, fn in NOT_OPEN:
    SIDE[kind] = jsonl('findings/%s.jsonl' % fn)
    for d in SIDE[kind]: assert d['status'] == 'raw' and raw_kind(d) == kind, (fn, d['id'])
WD = tsv('findings/withdrawn.tsv'); DUP = tsv('findings/duplicates_of_open.tsv')
status_of = {d['id']: d['status'] for d in REC}
status_of.update({d['id']: 'not open: ' + k.replace('_', ' ') for k, v in SIDE.items() for d in v})
status_of.update({r['id']: 'withdrawn' for r in WD}); status_of.update({r['id']: 'duplicate' for r in DUP})
live = [d for d in REC if not d.get('merged_into')]       # a record merged into another is the same mistake, counted once
qmap = {(r['id'], r['pattern']): r for r in Q}
regmap = {r['id']: r for r in REG}
_diff = {}


def calc_figure(adapter, row_id, heading):
    if adapter not in _diff:
        p = 'data/diffs/%s.jsonl' % adapter; m = {}
        if os.path.exists(p):
            for x in jsonl(p)[1:]: m[x.get('id')] = x
        _diff[adapter] = m
    x = _diff[adapter].get(row_id)
    return ((x or {}).get('calc') or {}).get(heading) if x else None


def countries(d):
    c = d.get('countries')
    if not c:
        m = re.match(r'^[A-Z0-9]+-([A-Z]{2})-', str(d.get('id', ''))); c = [m.group(1)] if m else []
    return [GB(str(x).split('-')[0][:2].upper()) for x in (c or [])] or ['??']


TYPES = [('income tax and pay withholding', r'income|pit\b|paye|payroll|withhold|lohnsteuer|salar|wage|irpf|ir\b|impôt sur le revenu|einkommen'),
         ('social contributions', r'social|contribution|pension|insurance|ssc|nis\b|nssf|urssaf|cotis|sozial|ahv|kv\b|health'),
         ('VAT and sales tax', r'\bvat\b|gst|sales tax|value added|mwst|tva|iva\b'),
         ('property, transfer and stamp duty', r'property|transfer|stamp|land|real.?estate|conveyanc|dmto|immobil'),
         ('vehicle tax', r'vehicle|motor|car\b|ipva|ved\b|kfz'),
         ('inheritance and gift tax', r'inherit|gift|estate duty|erbschaft|schenk|succession'),
         ('company tax', r'corporat|company|business income|cit\b')]
def tax_type(d):
    m = PIPE.match(str(d.get('id', ''))); a = m.group(2) if m else None
    t = ' '.join(str(d.get(k) or '') for k in ('tax', 'calculator', 'title')) + ' ' + ((regmap.get(a) or {}).get('tax', '') if a else '')
    for name, rx in TYPES:
        if re.search(rx, t, re.I): return name
    return 'other or not stated'


def severity(d):
    m = PIPE.match(str(d.get('id', '')))
    if m:
        r = qmap.get((m.group(2), m.group(3)))
        if r:
            try:
                rc = json.loads(r.get('rep_case') or '{}'); rd = json.loads(r.get('rep_diff') or '{}')
                for h, dv in rd.items():
                    if isinstance(dv, (int, float)):
                        cv = calc_figure(m.group(2), rc.get('row'), h)
                        if isinstance(cv, (int, float)) and abs(cv) > 0: return abs(dv) / abs(cv)
                        if isinstance(cv, (int, float)) and cv == 0 and dv: return 1.0
            except Exception: pass
    p = re.search(r'(\d+(?:\.\d+)?)\s?%', str(d.get('size') or ''))
    if p:
        v = float(p.group(1)) / 100
        return v if v < 50 else None
    return None


def bucket(v):
    if v is None: return 'size not recorded'
    return 'major (10 % or more of the figure)' if v >= 0.10 else 'moderate (1-10 %)' if v >= 0.01 else 'minor (under 1 %)'


by_country = collections.defaultdict(collections.Counter); by_type = collections.defaultdict(collections.Counter)
by_sev = collections.defaultdict(collections.Counter); calcs = collections.defaultdict(collections.Counter)
for d in live:
    st = d['status']
    for c in countries(d): by_country[c][st] += 1
    by_type[tax_type(d)][st] += 1; by_sev[bucket(severity(d))][st] += 1
    m = PIPE.match(str(d.get('id', '')))
    calcs[m.group(2) if m else str(d.get('calculator') or d.get('title') or d.get('id'))[:70]][st] += 1
tab = lambda dd: {k: [sum(v.values()), v.get('confirmed', 0), v.get('second-checked', 0) + v.get('audited by a senior', 0), v.get('raw', 0)] for k, v in dd.items()}
qc = [r for r in Q if r.get('status') == 'confirmed']
OUT['mistakes'] = {
    'open_distinct': len(live), 'open_calculators': len(calcs), 'open_countries': len([c for c in by_country if c != '??']),
    'by_rung': {st: {'mistakes': sum(1 for d in live if d['status'] == st), 'calculators': sum(1 for c in calcs.values() if c.get(st)),
                     'countries': sum(1 for k, c in by_country.items() if k != '??' and c.get(st))} for st, _ in RUNGS},
    'not_counted': {'duplicates': len(DUP), 'withdrawn': len(WD), 'merged_into_another_open_record': sum(1 for d in REC if d.get('merged_into')),
                    'put_down_to_the_model': len(SIDE['model_error']), 'not_settled': len(SIDE['not_settled'])},
    'not_counted_model_errors': {'records': len(SIDE['model_error']), 'calculators': len({PIPE.match(d['id']).group(2) for d in SIDE['model_error'] if PIPE.match(d['id'])}),
                                 'countries': len({c for d in SIDE['model_error'] for c in countries(d)})},
    'not_counted_not_settled': {'records': len(SIDE['not_settled']), 'calculators': len({PIPE.match(d['id']).group(2) for d in SIDE['not_settled'] if PIPE.match(d['id'])}),
                                'countries': len({c for d in SIDE['not_settled'] for c in countries(d)})},
    'all_registry_records': len(REC) + len(WD) + len(DUP) + sum(len(v) for v in SIDE.values()),
    'by_source': {st: {'pattern_pipeline': sum(1 for d in live if d['status'] == st and pipe(d)), 'earlier_per_record_reviews': sum(1 for d in live if d['status'] == st and not pipe(d))} for st, _ in RUNGS},
    'calculator_wrong_patterns': {'patterns': len(qc), 'calculators': len({r['id'] for r in qc}),
                                  'now_in_registry_as': dict(collections.Counter(status_of.get('CALC-%s-%s-%s' % (r['country'], r['id'], r['pattern']), 'no record') for r in qc))},
    'by_severity [open, confirmed, second-checked or senior-audited, found]': tab(by_sev),
    'by_type_of_tax [open, confirmed, second-checked or senior-audited, found]': tab(by_type),
    'confirmed_with_a_quotation': sum(1 for d in live if d['status'] == 'confirmed' and any(e.get('quote') for e in d.get('evidence') or [])),
}

# ---------------------------------------------------------------- 4 value covered (tools/priority.py is the value method)
sp = importlib.util.spec_from_file_location('priority', 'tools/priority.py'); P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
order = {'ready': 0, 'todo': 1}; best = {}
for r in REG:
    u = norm_url(r.get('url'))
    if u and (u not in best or order.get(r['adapter_status'], 2) < order.get(best[u]['adapter_status'], 2)): best[u] = r
NC = {r['id'] for r in tsv('registry/status_reasons.tsv') if r.get('triage_category')}   # rows triaged as not a calculator when the value method was set
ALT = {l.split('\t')[0] for l in open('registry/secondary_sources.tsv', encoding='utf-8', errors='replace') if len(l.split('\t')) > 1 and l.split('\t')[1].startswith('duplicate-of-')}
rows = [r for r in best.values() if not (r['id'] in (NC | ALT) and (r['adapter_status'] != 'ready' or r['id'] in ALT))]
P.rank_within(rows)
total = sum(P.value(r)[0] for r in rows if r.get('kind') in P.EASE) or 1
FIX = {l.strip() for l in open('data/adapters_on_repair_list.tsv', encoding='utf-8')} - {'id', ''}
covered_share = round(sum(P.value(r)[0] for r in rows if r['adapter_status'] == 'ready') / total, 3); covered_ready = sum(1 for r in rows if r['adapter_status'] == 'ready')
# The working-check measure was published with a slightly wider row set than the covered share above: a ready row marked as a
# duplicate of another calculator is dropped only when it is also on the not-a-calculator list. Reproduced as published.
ALT_ANY = {l.split('	')[0] for l in open('registry/secondary_sources.tsv', encoding='utf-8', errors='replace') if '	duplicate-of-' in l}
rows = [r for r in best.values() if not (r['id'] in NC and (r['adapter_status'] != 'ready' or r['id'] in ALT_ANY))]
P.rank_within(rows)
total = sum(P.value(r)[0] for r in rows if r.get('kind') in P.EASE) or 1


def share(path):
    """(share of compared cases that differ, compared cases); too few priced cases counts as 1.0 = not a working check"""
    if not os.path.exists(path): return None, 0
    d = jsonl(path)[1:]
    comp = [r for r in d if r.get('calc') is not None and r.get('model') and not r.get('model_not_modelled') and all(v is not None for v in r['model'].values())]
    if len(comp) < max(3, 0.3 * len(d)): return 1.0, len(comp)
    return sum(1 for r in comp if r.get('flagged')) / len(comp), len(comp)


bundle = {'working': 0.0, 'broken': 0.0, 'suspect': 0.0}; kept = {'working': 0.0, 'broken': 0.0, 'suspect': 0.0, 'not_reswept': 0.0}
n = {'kept_swept': 0, 'not_reswept': 0, 'newly_working': 0, 'regressions': 0, 'kept_only': 0}; nb = collections.Counter()
for r in rows:
    i = r['id']
    if r['adapter_status'] != 'ready': continue
    v = P.value(r)[0] / total
    if not os.path.exists('data/diffs/%s.jsonl' % i):
        sk, _ = share('data/diffs_kept/%s.jsonl' % i)
        if sk is None: continue
        n['kept_swept'] += 1; n['kept_only'] += 1
        kept['broken' if (i in FIX and sk >= 0.2) else ('suspect' if sk >= 0.8 else 'working')] += v; continue
    sb, _ = share('data/diffs/%s.jsonl' % i)
    stb = 'broken' if i in FIX else ('suspect' if (sb or 0) >= 0.8 else 'working')
    bundle[stb] += v; nb[stb] += 1
    sk, _ = share('data/diffs_kept/%s.jsonl' % i)
    if sk is None:
        kept['not_reswept'] += v; n['not_reswept'] += 1; kept[stb] += v; continue
    n['kept_swept'] += 1
    stk = 'broken' if (i in FIX and sk >= 0.2) else ('suspect' if sk >= 0.8 else 'working')
    kept[stk] += v
    if stb != 'working' and stk == 'working': n['newly_working'] += 1
    elif stb == 'working' and stk != 'working': n['regressions'] += 1
ready_ids = {r['id'] for r in rows if r['adapter_status'] == 'ready'}
cmp_n = dif_n = exact = swept = 0
for i in ready_ids:
    p = 'data/diffs/%s.jsonl' % i
    if not os.path.exists(p): continue
    swept += 1; a = f = 0
    for x in jsonl(p)[1:]:
        if x.get('calc') is None or x.get('model') is None: continue
        a += 1; f += 1 if x.get('flagged') else 0
    cmp_n += a; dif_n += f; exact += 1 if (a and not f) else 0
OUT['value_covered'] = {
    'distinct_adaptable_calculators_with_a_ready_adapter': covered_ready,
    'share_of_value_with_a_ready_adapter': covered_share,
    'frozen_bundle': {k: round(v, 3) for k, v in bundle.items()}, 'frozen_bundle_adapters': dict(nb),
    'kept_builds': {k: round(v, 3) for k, v in kept.items()}, 'kept_counts': n}
OUT['test_cases'] = {'cases_compared': cmp_n, 'cases_differing': dif_n, 'adapters_matching_in_every_case': exact, 'adapters_swept': swept,
                     'sweep_files_frozen_bundle': len(glob.glob('data/diffs/*.jsonl')), 'sweep_files_kept_builds': len(glob.glob('data/diffs_kept/*.jsonl'))}

# ---------------------------------------------------------------- 5 checks without the model
V = jsonl('findings/verifier.jsonl'); vi = {}
for d in V: vi[d.get('id')] = vi.get(d.get('id'), False) or bool(d.get('pass'))
OUT['verifier'] = {'recheck_lines': len(V), 'lines_passed': sum(1 for d in V if d.get('pass')), 'distinct_mistakes': len(vi), 'distinct_mistakes_passed': sum(1 for x in vi.values() if x)}
sl = {}
for l in open('data/statute_spot_list.tsv', encoding='utf-8').read().splitlines()[1:]:
    f = l.split('\t')
    if len(f) > 2: sl[f[2]] = float(f[1])
lg = [l.split('\t') for l in open('data/statute_spot_checks.tsv', encoding='utf-8').read().splitlines()[1:] if l.strip()]
vv = lambda k: {f[0] for f in lg if len(f) > 5 and f[5].strip() == k}
bb = [r for r in best.values() if r['id'] not in (NC | {'id'})]; P.rank_within(bb)
tt = sum(P.value(r)[0] for r in bb if r.get('kind') in P.EASE) or 1
val = {r['id']: P.value(r)[0] / tt for r in bb}
OUT['statute_spot_checks'] = {'calculators_checked': len({f[0] for f in lg}), 'agree': len(vv('agrees')), 'calculator_wrong': len(vv('calculator_error')), 'adapter_wrong': len(vv('adapter_error')),
                              'unclear': len(vv('unclear')), 'share_of_value_agree_or_wrong': round(sum(sl.get(i) or val.get(i, 0) for i in vv('agrees') | vv('calculator_error')), 3)}


def num(s):
    try: return sum(float(x) for x in s.replace(',', '').split('+'))
    except Exception: return None


W = [l.split('\t') for l in open('data/worked_examples.tsv', encoding='utf-8').read().splitlines() if l.strip()]
W = [f for f in W if len(f) >= 7 and num(f[4]) is not None]
ok = lambda e, x: x is not None and abs(x - e) <= max(1.0, 0.005 * abs(e))
cal = {}
for f in W:
    if f[1] in ('', 'N/A') or num(f[5]) is None: continue
    cal.setdefault(f[1], []).append(ok(num(f[4]), num(f[5])))
OUT['worked_examples'] = {'examples': len(W), 'countries': len({f[0] for f in W}), 'calculators_compared': len(cal), 'calculators_agree_on_every_example': sum(1 for v in cal.values() if all(v)),
                          'calculators_differ': sum(1 for v in cal.values() if not all(v)), 'examples_model_priced': sum(1 for f in W if num(f[6]) is not None),
                          'examples_model_differs': sum(1 for f in W if num(f[6]) is not None and not ok(num(f[4]), num(f[6])))}

# ---------------------------------------------------------------- 6 statutes, versions, integrity
ST = tsv('statutes/INDEX.tsv')
OUT['statutes'] = {'official_urls': len(ST), 'with_a_held_copy_and_sha256': sum(1 for r in ST if r['sha256']), 'texts_in_repo': sum(1 for r in ST if r['text_in_repo']), 'countries': len({r['country'] for r in ST})}
bund = collections.Counter()
for d in ('data/diffs', 'data/diffs_kept'):
    for f in glob.glob(d + '/*.jsonl'):
        with open(f, encoding='utf-8', errors='replace') as fh:
            try: bund['%s: %s' % (d.split('/')[1], json.loads(fh.readline())['meta'].get('bundle'))] += 1
            except Exception: bund['%s: unreadable header' % d.split('/')[1]] += 1
OUT['model_builds_used_by_sweeps'] = dict(sorted(bund.items()))
bad = []
if '--quick' not in sys.argv:
    for r in ST:
        if r['text_in_repo'] and (not os.path.exists(r['text_in_repo']) or sha256(r['text_in_repo'], gz=True) != r['sha256']): bad.append(r['text_in_repo'])
    man = tsv('raw_cache/MANIFEST.tsv'); files = 0
    for r in man:
        parts = sorted(glob.glob('raw_cache/%s' % r['archive']) + glob.glob('raw_cache/%s.part*' % r['archive']))
        h = hashlib.sha256()
        for p in parts:
            with open(p, 'rb') as f:
                for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
        files += int(r['files'])
        if not parts or h.hexdigest() != r['sha256']: bad.append(r['archive'])
    OUT['integrity'] = {'statute_texts_matching_their_sha256': sum(1 for r in ST if r['text_in_repo']) - sum(1 for b in bad if b.startswith('statutes')),
                        'raw_cache_archives_matching_their_sha256': len(man) - sum(1 for b in bad if not b.startswith('statutes')), 'cached_calculator_responses_in_archives': files, 'bad': bad}
# every evidence reference of an open mistake must resolve to a verdict line in this repo
miss = tot = 0
_lines = {}
for d in live:
    for s in d.get('sources') or []:
        p = s.get('path') or ''
        if not p.endswith('.jsonl'): continue
        tot += 1
        if p not in _lines: _lines[p] = sum(1 for _ in open(p, encoding='utf-8', errors='replace')) if os.path.exists(p) else -1
        if _lines[p] < int(s.get('line') or 0): miss += 1
OUT['evidence_references'] = {'verdict_line_references_of_open_mistakes': tot, 'not_resolving_in_this_repo': miss}

# ---------------------------------------------------------------- compare
if '--write' in sys.argv:
    json.dump(OUT, open('EXPECTED.json', 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1); print('EXPECTED.json written'); sys.exit(0)
EXP = json.load(open('EXPECTED.json', encoding='utf-8'))
if '--quick' in sys.argv: EXP.pop('integrity', None)
fails = []


def cmp(a, b, path):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)): cmp(a.get(k), b.get(k), path + [k])
    elif a != b: fails.append('%s: expected %r, recomputed %r' % (' / '.join(path), a, b))


cmp(EXP, json.loads(json.dumps(OUT)), [])
m = OUT['mistakes']; r = m['by_rung']
print('registry rows %d (%d distinct URLs, %d country codes), ready adapters %d' % (OUT['registry']['rows'], OUT['registry']['distinct_urls'], OUT['registry']['country_codes'], OUT['registry']['rows_by_adapter_status'].get('ready', 0)))
print('difference patterns %d from %d adapters; judged %d; calculator-wrong verdicts %d' % (OUT['patterns']['patterns'], OUT['patterns']['adapters_with_a_pattern'], OUT['patterns']['judged'], qs.get('confirmed', 0)))
print('open mistakes %d = confirmed %d + senior-audited %d + second-checked %d + found %d; duplicates %d, withdrawn %d' % (
    m['open_distinct'], r['confirmed']['mistakes'], r['audited by a senior']['mistakes'], r['second-checked']['mistakes'], r['raw']['mistakes'], len(DUP), len(WD)))
print('not counted as open: %d put down to the model, %d not settled' % (len(SIDE['model_error']), len(SIDE['not_settled'])))
print('confirmed mistakes: %d in %d calculators, %d countries' % (r['confirmed']['mistakes'], r['confirmed']['calculators'], r['confirmed']['countries']))
print('value under a working check: kept builds %.1f %%, frozen bundle %.1f %%; with a ready adapter %.1f %%' % (100 * OUT['value_covered']['kept_builds']['working'], 100 * OUT['value_covered']['frozen_bundle']['working'], 100 * OUT['value_covered']['share_of_value_with_a_ready_adapter']))
print('test cases compared %d, differing %d' % (cmp_n, dif_n))
if fails:
    print('\nFAIL: %d figure(s) differ from EXPECTED.json' % len(fails)); [print('  ' + f) for f in fails[:60]]; sys.exit(1)
print('\nOK: every recomputed figure matches EXPECTED.json')
