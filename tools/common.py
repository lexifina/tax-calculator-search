"""Shared paths and helpers (no network here). Paths are relative to the repository root; set CALC_ROOT to use another tree."""
import os, sys, json, csv, re, hashlib, time
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

HOME = os.path.expanduser('~')
CALC = os.environ.get('CALC_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.dirname(CALC)
E = os.environ.get   # CALC_DIFFS / CALC_PACKS / CALC_QUEUE / CALC_REGISTRY redirect the outputs (used by test_calc.sh only)
RAW, DIFFS, PACKS = CALC + '/raw', E('CALC_DIFFS') or CALC + '/data/diffs', E('CALC_PACKS') or CALC + '/packs'   # raw/ = raw_cache/*.tar.gz unpacked
REGISTRY, QUEUE = E('CALC_REGISTRY') or CALC + '/registry/registry.tsv', E('CALC_QUEUE') or CALC + '/data/queue.tsv'
LAW_INDEX = CALC + '/statutes/INDEX.tsv'
INBOX_MODEL_ERROR = CALC + '/out/model_error'
RAW_CAP_BYTES = 2 * 1024 ** 3
REG_COLS = ['id', 'country', 'tax', 'tax_year', 'url', 'kind', 'adapter_status', 'last_sweep']
Q_COLS = ['id', 'pattern', 'country', 'tax_year', 'headings', 'sign', 'shape', 'bucket', 'region',
          'group_size', 'rep_case', 'rep_diff', 'status', 'pack']


# ---- what a calculator computes (calc4, 29 Nov 2026): the case kinds model.py runs besides the household
CASE_KINDS = ('household', 'company', 'transfer', 'supply', 'vehicle')
_KIND_RX = [('vehicle', r'vehicle|motor|\bcar\b|road tax|vehicle excise|registration tax|automobile'),
            ('company', r'corporat|compan(y|ies)|enterprise income|\bcit\b|profits? tax|business (profit|income) tax|soci[eé]t[eé]|sociedades|k[oö]rperschaft'),
            ('transfer', r'stamp|transfer (duty|tax)|land (transfer|transaction)|conveyance|deed|inherit|\bgift|estate tax|\breet\b|acquisition tax|property (purchase|transfer|transaction)|mutation|droits de|realty transfer|real estate (excise|transfer)|purchase tax|erbschaft|schenkung'),
            ('supply', r'\bvat\b|\bgst\b|value.added|sales tax|\btva\b|\biva\b|consumption tax|goods and services|\bicms\b')]
_NOT_RX = r'customs|import|property tax|land tax|council tax|export duty|fuel|cigarette|excise tax on|withholding|payroll|social|pension|self.employed|personal income'
# a NOTES.tsv 'manual' whose reason only says the calculator does not fit the household model: now adaptable (company / transfer / supply / vehicle kinds)
_HH_REASON_RX = r'household|not expressible|cannot be expressed|not modelled|not modeled|model keys|outside .{0,40}(scope|model)|attributes? not|not adaptable|keys? not'
_STATIC_RX = r'static|empty url|no url|no (online |live )?calculator|not a calculator|download|login|pdf|spreadsheet|brochure|guide|npm|blank|requires'


def model_kind(tax, rid=''):
    """household | company | transfer | supply | vehicle: what the calculator computes, from its registry tax text (and id)"""
    t = ((tax or '') + ' ' + (rid or '')).lower().replace('_', ' ')
    if re.search(_NOT_RX, t) and not re.search(r'corporate income|company income|enterprise income|\bcit\b', t): return 'household'
    for k, rx in _KIND_RX:
        if re.search(rx, t): return k
    return 'household'


def reclass_manual_to_todo(kind, tax, rid, reason):
    """True when a NOTES 'manual' row is a live calculator (html-form / json-api / js-app) of a company, transaction, supply or vehicle whose only
    stated reason is that the household model cannot express it"""
    return (kind in ('html-form', 'json-api', 'js-app') and model_kind(tax, rid) != 'household'
            and bool(re.search(_HH_REASON_RX, reason or '', re.I)) and not re.search(_STATIC_RX, reason or '', re.I))


def sha1_of(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def read_tsv(path):
    if not os.path.exists(path): return []
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_tsv(path, cols, rows):
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([str(r.get(c, '')).replace('\t', ' ').replace('\n', ' ') for c in cols])
    os.replace(tmp, path)


def raw_bytes():
    n = 0
    for dp, _, fs in os.walk(RAW):
        for f in fs:
            try: n += os.path.getsize(os.path.join(dp, f))
            except OSError: pass
    return n


def load_adapter(aid):
    import importlib.util
    p = '%s/adapters/%s.py' % (CALC, aid)
    if not os.path.exists(p): raise SystemExit('no adapter %s' % p)
    spec = importlib.util.spec_from_file_location('adapter_' + aid, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def update_registry(aid, **kv):
    rows = read_tsv(REGISTRY)
    for r in rows:
        if r['id'] == aid: r.update({k: str(v) for k, v in kv.items()})
    write_tsv(REGISTRY, REG_COLS, rows)


def heads_by_code(heads):
    """model heads {'name [1100]': due} -> {'1100': sum}"""
    out = {}
    for k, v in heads.items():
        m = re.search(r'\[(\d+)\]\s*$', k)
        out[m.group(1) if m else k] = out.get(m.group(1) if m else k, 0) + v
    return out


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
