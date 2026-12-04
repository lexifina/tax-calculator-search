#!/usr/bin/env python3
"""model.py <CC> <year> <cases.json>   -- run household cases through the country's frozen model (read-only).
Library: run_cases(cc, year, cases, bundle=XB4) -> list of
  {"total","benefits","currency","heads":{"name [oecd]":due},"unsupported":[...]}  or  {"error": "..."}
A case is the input-contract dict: {"wages":annual, "age":45, "married":false, "children":[ages], "pension":0, "selfEmployment":0,
  "spouse":{...adult keys}, "adult":{...extra adult keys}, "household":{...extra household keys}}.
CASE KINDS (29 Nov, calc4): a case without "kind" (or "kind":"household") is the household case above and runs EXACTLY as before.
  {"kind":"company",  "profit":P, "turnover":T | "turnover_mult":m, "flags":{company keys}, "company":{more company keys}, "entityKind":.., "sales":[..], "inputs":[..]}
        -> corporate income tax, OECD 1200 (company line, entity "company")
  {"kind":"transfer", "transfer":"property", "price":X, "asset_kind":"home", "buyer":"individual|company", "first_home", "additional_home", "non_resident",
        "region", "used", "assessed", "date", "dwellings", "record":{more purchases[] keys}}                  -> 4400 (stamp / transfer duty)
  {"kind":"transfer", "transfer":"gift|inheritance", "amount":X, "relation":"child|spouse|...", "recipientAge", "asset_kind", "home_value",
        "business_value", "real_property_value", "prior", "assessed", "record":{more transfers[] keys}}      -> 4300
  {"kind":"supply",   "net":N, "good":"other", "export":false, "use":"taxable|exempt", "inputs_net":I, "sale":{more sales[] keys}}  -> VAT 5111 (5110 = 5111)
  {"kind":"vehicle",  "value":V, "vehicleKind":"car", "engineCcm", "engineKw", "co2GKm", "massKg", "fuel", "firstRegYear", "euroClass", "listPrice", ... (registry assets[] vehicle keys)} -> 5200
  {"kind":"document", "document":"contract|receipt|lease|loan|shareTransfer|cheque|bill|insurancePolicy|powerOfAttorney|other", "amount":X,
        "count", "termMonths", "onDemand", "role", "counterparty", "paymentMethod", "date", "class", "record":{more documents[] keys}}
        -> stamp duty on the instrument (documents[] of kernel 2.16; read on XB7 by BF BJ GA GN KM LB ML SN ZM only; elsewhere 'not modelled')
  NEW INPUTS (29 Nov): household cases take "region" (UK scotland, IT regions), "usState" (US: CA IL GA modelled), "provinceDec31" (CA);
  transfer cases take "homes_after" (KR), "buyer_profile" (SG), "related_party", "transaction_tax_exempt", "purchaser_status" (= buyer_status),
  and for gifts/inheritances "years_before_death", "qualifying_home_value", "donor_state", "estate_tax_exempt", "estate_id"; vehicle cases take "region"
  (assets[].region; no model reads it yet). Each is added only when the case has it: cases without them run exactly as before.
  A household case's "ext" {purchases|transfers|assets|consumption|disposals: [..]} now reaches the line (before 29 Nov it was dropped).
  30 Nov: a supply case takes "turnover" (default USD 5 million in local currency, above every registration threshold; it was = the sale);
  case["extra"] {..} (adapters' extra_points) becomes the case's own fields; a document case of a model that does not read documents[] is 4400
  'not modelled' (its result equals the household without the document).
  30 Nov: named headings 'CODE:Name[,Name2]' compare one or more named model heads (named_value(), heading_status()).
  Every kind also takes "age" (household kinds), "household":{}, "ext":{} (extra top-level line keys), "lists":{"purchases":[..]} for company lines.
  Result of a non-household case: the household result keys plus "kind", "by_oecd" {code: due}, "status" {code: "modelled" | "not modelled" | "not levied"}.
  A heading the model does not compute has status "not modelled" and no value: NEVER read it as 0 (see heading_status()).
Method: the country's frozen binary on bundle XB4-d14e319b7e90, one JSON line per household on stdin, via the
helpers of KIT/probe.py (build_line, cmd_for). Never writes under bundles/ (own run directory, no bytecode)."""
import os, sys, json, subprocess
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'; sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get('LEAN_TAX_KIT') or os.path.expanduser('~/lean-tax-models/kit'))   # probe.py (build_line, cmd_for) ships with the model builds, not with this repo
import probe


def _cmd_for(bundle, cc):
    """The kept build of Hong Kong is filed under HK (it takes CN-HK households directly; Macau is filed as CN-MO): when no build is
    found for a "CN-" code, try the code without "CN-". The household keeps its own country code."""
    try:
        return probe.cmd_for(bundle, cc)
    except SystemExit:
        if cc.upper().startswith("CN-"):
            return probe.cmd_for(bundle, cc[3:])
        raise

BUNDLE = os.environ.get('CALC_BUNDLE') or 'XB4-d14e319b7e90'   # CALC_BUNDLE=XB7-46698e150af8 picks another frozen bundle (read-only)
RUNDIR = os.environ.get('CALC_RUNDIR') or '/tmp/calc_run'


# (29 Nov 2026): named household fields -> household keys the models read (probe on XB7: region UK scotland + IT regions,
# usState US CA/IL/GA, provinceDec31 CA). Added only when the case has the field, so every existing case runs exactly as before.
HH_FIELDS = (('region', 'region'), ('usState', 'usState'), ('provinceDec31', 'provinceDec31'))


def _hh_fields(c, h):
    add = {dst: c[src] for src, dst in HH_FIELDS if src in c}
    return dict(h, **add) if add else h


def to_unit(c, cc, year):
    ad = {'age': c.get('age', 45)}
    for k in ('wages', 'selfEmployment', 'pension'):
        if k in c: ad[k] = c[k]
    ad.update(c.get('adult') or {})
    _hh = dict(c.get('household') or {})
    if cc.upper() == 'US' and _hh.get('state') and not _hh.get('usState') and not c.get('usState'):
        _hh['usState'] = str(_hh['state']).upper()   # 30 Nov 16:00: US state adapters pass household 'state'; the US model reads 'usState'
    u = {'country': cc, 'year': year, 'adults': [ad], 'married': bool(c.get('married', False)),
         'children': [{'age': a} for a in c.get('children', [])], 'household': _hh_fields(c, _hh)}
    if c.get('spouse'):
        u['adults'].append(dict({'age': c.get('age', 45), 'wages': 0}, **c['spouse']))
    elif c.get('married'):   # 30 Nov 11:10 (blind judge audit): a married case with no spouse adult was taxed as single by every model
        u['adults'].append({'age': c.get('age', 45), 'wages': 0})   # that taxes couples jointly; the usual one-earner couple
    if c.get('ext'):   # 29 Nov: a household case's "ext" (purchases[], transfers[], assets[], consumption[] ...) was dropped here, so
        u['ext'] = c['ext']   # AE_ftavat DE_bayern EE_emta FR_anil UK_wra compared against model 0; probe.build_line puts it on the line
    return u


def _run(cmd, lines):
    p = subprocess.run(cmd, input='\n'.join(json.dumps(l) for l in lines) + '\n', capture_output=True, text=True,
                       timeout=170, cwd=RUNDIR)
    out = {}
    for raw in p.stdout.splitlines():
        try: o = json.loads(raw)
        except Exception: continue
        if o.get('id') is not None: out[str(o['id'])] = o
    return out, p.stderr[-200:]


def _us_minimal(line):
    """30 Nov 17:20 (calculator session): the US state income-tax rules (MD, HI, IA, SC ...) only price a household whose keys are all in
    their stated scope and decline any other key, even married false or interest 0. build_line fills every default, so a US line drops the
    zero/false/empty defaults, the household 'country' (on the line already) and the adapters' 'state' alias (usState carries it).
    The federal result is unchanged (checked on single, married, children, self-employed cases)."""
    h = dict(line.get('household') or {})
    keep = {'id', 'year', 'adults', 'usState'}
    h = {k: v for k, v in h.items() if k in keep or (k not in ('country', 'state') and v not in (0, 0.0, False, [], {}, '', None))}
    h['adults'] = [{k: v for k, v in a.items() if k in ('age', 'id') or v not in (0, 0.0, False, [], {}, '', None)} for a in h.get('adults') or []]
    out = dict(line); out['household'] = h
    return out


def _run_households(cc, year, cases, bundle=BUNDLE, chunk=200):
    try: os.nice(15)
    except Exception: pass
    os.makedirs(RUNDIR, exist_ok=True)
    cmd = _cmd_for(bundle, cc)
    res = []
    for i in range(0, len(cases), chunk):
        part = cases[i:i + chunk]
        lines = [probe.build_line(to_unit(c, cc, year), {'country': cc, 'year': year}, 'c%d' % j)[1] for j, c in enumerate(part)]
        if cc.upper() == 'US': lines = [_us_minimal(l) for l in lines]
        o, err = _run(cmd, lines)
        for j in range(len(part)):
            r = o.get('c%d' % j)
            if r is None: res.append({'error': 'no output ' + err[-80:]}); continue
            if 'error' in r: res.append({'error': str(r['error'])[:120]}); continue
            heads = {}
            for t in (r.get('taxes') or []):
                if t.get('due'):
                    k = '%s [%s]' % (str(t.get('tax') or '')[:40], t.get('oecd') or '')
                    heads[k] = heads.get(k, 0) + t['due']
            res.append({'total': r.get('total') or 0, 'benefits': r.get('benefits') or 0, 'currency': r.get('currency'),
                        'heads': heads, 'unsupported': [str(u)[:100] for u in (r.get('unsupported') or [])][:3]})
    return res


# ---------------------------------------------------------------- case kinds beyond the household (calc4, 29 Nov 2026)
import re as _re
CASE_KINDS = ('household', 'company', 'transfer', 'supply', 'vehicle', 'document')
# (29 Nov 2026): documents[] of kernel 2.16 (stamp duty on instruments); keys of registry/inputs.jsonl 'documents.*'
DOC_KEYS = ('count', 'sheets', 'termMonths', 'onDemand', 'role', 'counterparty', 'paymentMethod', 'date', 'class')
DOC_KINDS = ('receipt', 'contract', 'lease', 'loan', 'shareTransfer', 'cheque', 'bill', 'insurancePolicy', 'powerOfAttorney', 'other')
# models that read documents[] on XB7 (probe 29 Nov). Elsewhere a document case whose result equals the same household without the document
# gets 4400 'not modelled' (a model that starts to read documents shows a difference and is then 'modelled' without a change here).
DOC_READERS = frozenset('BF BJ GA GN KM LB ML SN ZM'.split())
# named property-purchase fields -> purchases[] keys read by a model (probe on XB7: KR homesAfter, SG buyerProfile)
PURCHASE_EXTRA = (('homes_after', 'homesAfter'), ('buyer_profile', 'buyerProfile'), ('related_party', 'relatedParty'),
                  ('transaction_tax_exempt', 'transactionTaxExempt'), ('purchaser_status', 'purchaserStatus'))
TRANSFER_EXTRA = (('years_before_death', 'yearsBeforeDeath'), ('qualifying_home_value', 'qualifyingHomeValue'), ('donor_state', 'donorState'),
                  ('estate_tax_exempt', 'estateTaxExempt'), ('estate_id', 'estateId'))
ALIAS = {'5110': ['5111']}
STATUS_CODES = ['1100', '1200', '1300', '2100', '2200', '3000', '4100', '4200', '4300', '4400', '4500', '5111', '5112', '5113', '5120', '5121', '5200', '6000']
VEH_KEYS = ('vehicleKind', 'engineCcm', 'engineKw', 'fiscalHp', 'co2GKm', 'massKg', 'fuel', 'firstRegYear', 'firstRegMonth', 'firstRegDate', 'seats',
            'months', 'registeredThisYear', 'euroClass', 'listPrice', 'heldFrom', 'heldTo', 'km')
CO_KEYS = ('employees', 'assets', 'sales', 'inputs', 'paymentsAbroad', 'rdSpend', 'dividendsReceived', 'interestExpense', 'small', 'shareGain',
           'charitableDonations', 'distributedBp', 'vatSmallEnterprise', 'consumptionTaxRegistered')


def case_kind(c):
    return c.get('kind') or 'household'


_FX = {}


def _big_turnover(cc):
    """USD 5 million in the country's currency (cover/data/meta.json fx, read once): a supply case's default turnover"""
    if not _FX:
        try: _FX.update({k: (v or {}).get('fx') for k, v in json.load(open(os.environ.get('LEAN_TAX_FX') or os.path.expanduser('~/lean-tax-models/meta.json'))).items() if isinstance(v, dict)})
        except Exception: _FX['_'] = None
    fx = _FX.get(cc) or 1.0
    return int(round(5e6 * fx))


def _flat(c):
    """30 Nov: an adapter's extra_points() put the inputs the model needs under case['extra'] (e.g. {'region': 'Scotland'},
    {'rde2': False}, {'regime': 'default'}); they become the case's own fields (a field the case already has wins). No 'extra': unchanged."""
    if 'extra' not in c: return c
    c2 = {k: v for k, v in c.items() if k != 'extra'}
    for k, v in (c.get('extra') or {}).items(): c2.setdefault(k, v)
    return c2


def _ival(x):
    return int(round(x)) if isinstance(x, (int, float)) and not isinstance(x, bool) else x


def _hh_line(c, cc, year, ident, extra):
    ad = {'age': c.get('age', 45), 'wages': 0, 'selfEmployment': 0, 'pension': 0}
    ad.update(c.get('adult') or {})
    h = {'country': cc, 'year': year, 'adults': [ad], 'married': bool(c.get('married', False)), 'children': [{'age': a} for a in c.get('children', [])]}
    h.update(c.get('household') or {}); h['id'] = ident
    # residence fields (usState, provinceDec31) for every kind; 'region' too for a document case (a transfer's or a vehicle's
    # 'region' is the purchase's or the vehicle's own region). Only when the case has the field.
    h.update({dst: c[src] for src, dst in HH_FIELDS if src in c and (src != 'region' or c.get('kind') == 'document')})
    d = {'kind': 'household', 'country': cc, 'year': year, 'schema': 'global/2.0', 'entity': 'household', 'household': h, 'id': ident}
    d.update(extra); d.update(c.get('ext') or {})
    return d


def _co_line(c, cc, year, ident, co, extra=None):
    d = {'id': ident, 'schema': 'global/2.0', 'entity': 'company', 'year': year, 'company': co}
    if c.get('entityKind'): d['entityKind'] = c['entityKind']
    for k, v in (c.get('lists') or {}).items(): d[k] = v
    d.update(extra or {}); d.update(c.get('ext') or {})
    return d


def to_line(c, cc, year, ident):
    """one non-household case -> the model's input line; raises (KeyError/ValueError) on an unknown kind or a missing amount"""
    k = case_kind(c)
    if k == 'company':
        co = dict(c.get('company') or {}); co.update(c.get('flags') or {})
        profit = _ival(c.get('profit', co.get('profit', 0))); co['profit'] = profit
        t = c.get('turnover', co.get('turnover'))
        if t is None: t = profit * c['turnover_mult'] if c.get('turnover_mult') else max(0, profit)
        co['turnover'] = _ival(t)
        for key in CO_KEYS:
            if key in c: co[key] = c[key]
        return _co_line(c, cc, year, ident, co)
    if k == 'supply':
        net = _ival(c['net']); sale = {'good': c.get('good', 'other'), 'net': net}
        if c.get('export'): sale['export'] = True
        sale.update(c.get('sale') or {})
        co = dict(c.get('company') or {}); co.update(c.get('flags') or {})
        co['sales'] = [sale] + list(c.get('more_sales') or [])
        inn = _ival(c.get('inputs_net', 0))
        if inn:
            inp = {'good': c.get('input_good', 'other'), 'net': inn}
            if c.get('use') in ('taxable', 'exempt'): inp['use'] = c['use']
            co['inputs'] = [inp]
        # 30 Nov: turnover was = the sale, so a seller below the registration threshold owed no VAT
        # (UK 90,000). Now 'turnover' is its own input; by default it is above every registration threshold (USD 5 million).
        co['profit'] = net - inn; co['turnover'] = _ival(c['turnover']) if c.get('turnover') is not None else max(net, _big_turnover(cc))
        return _co_line(c, cc, year, ident, co)
    if k == 'transfer':
        t = c.get('transfer', 'property')
        if t == 'property':
            rec = {'kind': c.get('asset_kind', 'home'), 'price': _ival(c['price'])}
            for src, dst in (('first_home', 'firstHome'), ('additional_home', 'additionalHome'), ('non_resident', 'nonResident'), ('region', 'region'),
                             ('used', 'used'), ('assessed', 'assessed'), ('date', 'date'), ('dwellings', 'dwellings'), ('market_value', 'marketValue'),
                             ('buyer_status', 'purchaserStatus')):
                if src in c: rec[dst] = c[src]
            if c.get('buyer') == 'company': rec['buyerCompany'] = True
            for src, dst in PURCHASE_EXTRA:
                if src in c: rec[dst] = c[src]
            rec.update(c.get('record') or {})
            if c.get('buyer') == 'company':
                co = dict(c.get('company') or {}); co.setdefault('profit', 0); co.setdefault('turnover', 0)
                return _co_line(c, cc, year, ident, co, {'purchases': [rec]})
            return _hh_line(c, cc, year, ident, {'purchases': [rec]})
        if t in ('gift', 'inheritance'):
            rec = {'kind': t, 'value': _ival(c['amount']), 'relation': c.get('relation', 'unrelated'), 'person': 0}
            for src, dst in (('recipientAge', 'recipientAge'), ('asset_kind', 'assetKind'), ('home_value', 'homeValue'), ('business_value', 'businessValue'),
                             ('real_property_value', 'realPropertyValue'), ('prior', 'prior'), ('assessed', 'assessed'), ('estate_value', 'estateValue'), ('date', 'date')):
                if src in c: rec[dst] = c[src]
            for src, dst in TRANSFER_EXTRA:
                if src in c: rec[dst] = c[src]
            rec.update(c.get('record') or {})
            return _hh_line(c, cc, year, ident, {'transfers': [rec]})
        raise ValueError('unknown transfer type %r' % t)
    if k == 'vehicle':
        rec = {'kind': 'vehicle', 'value': _ival(c.get('value', c.get('listPrice', 0)))}
        for key in VEH_KEYS:
            if key in c: rec[key] = c[key]
        for key in ('region', 'rde2'):   # assets[].region, rde2 (UK VED diesel column): no model reads them on XB7; filed as model gaps
            if key in c: rec[key] = c[key]
        rec.update(c.get('record') or {})
        return _hh_line(c, cc, year, ident, {'assets': [rec]})
    if k == 'document':   # one stamped instrument, documents[] of kernel 2.16 -> stamp duty (OECD 4400 or the model's code)
        dk = c.get('document', 'contract')
        if dk not in DOC_KINDS: raise ValueError('unknown document kind %r (one of %s)' % (dk, ', '.join(DOC_KINDS)))
        rec = {'kind': dk, 'amount': _ival(c['amount'])}
        for key in DOC_KEYS:
            if key in c: rec[key] = c[key]
        rec.update(c.get('record') or {})
        return _hh_line(c, cc, year, ident, {'documents': [rec] + list(c.get('more_documents') or [])})
    raise ValueError('unknown case kind %r' % k)


def _statuses(o):
    by = {str(k): v for k, v in (o.get('byOecd') or {}).items()}
    cov = {str(x) for x in (o.get('covered') or [])}
    nm = {str(x) for x in (o.get('notModelled') or [])}
    nl = {str(x.get('oecd')) for x in (o.get('notLevied') or []) if isinstance(x, dict)}
    for u in list(o.get('unsupported') or []) + list((o.get('pit') or {}).get('unsupported') or []):
        m = _re.match(r'\s*(\d{4})\b.*not modelled', str(u))
        if m: nm.add(m.group(1))
    st = {}
    for code in sorted(set(STATUS_CODES) | set(by) | cov | nm | nl):
        if code in nm: st[code] = 'not modelled'
        elif code in nl and code not in by: st[code] = 'not levied'
        elif code in by or code in cov: st[code] = 'modelled'
        else: st[code] = 'not modelled'
    st['5110'] = st.get('5111', 'not modelled')
    return st, by


def _norm_name(s):
    return _re.sub(r'[^a-z0-9]', '', str(s)[:40].lower())


US_FEDERAL_HEADS = {'incometax', 'additionalmedicare', 'niit'}   # '1100:@state' leaves these out (US adapters for a state's own tax)


def named_value(res, key):
    """30 Nov: a NAMED heading 'CODE:Name' or 'CODE:Name1,Name2' (e.g. '1100:OntarioHealthPremium',
    '1100:localIncomeTax,OntarioHealthPremium') is the sum of those named model heads of that OECD code (names compared without case,
    spaces or punctuation, on the first 40 characters as in res['heads']); a named head the result does not show is 0. None for a plain code."""
    if ':' not in str(key): return None
    code, names = str(key).split(':', 1)
    if names.strip() == '@state':   # 30 Nov 17:30 (calculator session): every head of CODE except the federal ones; None (not modelled) when none
        hs = [(m.group(1), v) for k, v in (res.get('heads') or {}).items() for m in [_re.match(r'(.*) \[([^\]]*)\]\s*$', k)] if m and m.group(2) == code]
        st = [v for n, v in hs if _norm_name(n) not in US_FEDERAL_HEADS]
        return sum(st) if st else None
    want = {_norm_name(n) for n in names.split(',') if n.strip()}
    tot = 0
    for k, v in (res.get('heads') or {}).items():
        m = _re.match(r'(.*) \[([^\]]*)\]\s*$', k)
        if m and m.group(2) == code and _norm_name(m.group(1)) in want: tot += v
    return tot


def heading_status(res, code):
    """(status, value) of one OECD heading in a non-household result; value is None when the status is 'not modelled' (never 0).
    A named heading 'CODE:Name' takes the status of CODE and the value of named_value()."""
    if ':' in str(code):
        st, _ = heading_status(res, str(code).split(':', 1)[0])
        return st, (None if st == 'not modelled' else named_value(res, code))
    codes = ALIAS.get(code, [code])
    st = res.get('status', {}); sts = [st.get(c, 'not modelled') for c in codes]
    if all(s == 'not modelled' for s in sts): return 'not modelled', None
    return ('modelled' if 'modelled' in sts else 'not levied'), sum(res.get('by_oecd', {}).get(c, 0) for c in codes)


def _run_kinds(cc, year, cases, bundle, chunk):
    res = [None] * len(cases)
    hh = [i for i, c in enumerate(cases) if case_kind(c) == 'household']
    if hh:
        for i, r in zip(hh, _run_households(cc, year, [cases[i] for i in hh], bundle, chunk)): res[i] = r
    rest = [i for i in range(len(cases)) if res[i] is None]
    cmd = _cmd_for(bundle, cc)
    for s in range(0, len(rest), chunk):
        part = rest[s:s + chunk]; lines = []; ids = {}
        for i in part:
            try:
                ln = to_line(cases[i], cc, year, 'k%d' % len(lines)); ids[len(lines)] = i; lines.append(ln)
            except Exception as e: res[i] = {'error': 'case: %s: %s' % (type(e).__name__, str(e)[:100])}
        if not lines: continue
        docs = [j for j, i in ids.items() if case_kind(cases[i]) == 'document'] if cc not in DOC_READERS else []
        if docs:   # the same household with no document, to tell an unread documents[] from a duty of 0
            lines.append(_hh_line(cases[ids[docs[0]]], cc, year, 'kbase', {}))
        o, err = _run(cmd, lines)
        for j, i in ids.items():
            r = o.get('k%d' % j)
            if r is None: res[i] = {'error': 'no output ' + err[-80:]}; continue
            if 'error' in r: res[i] = {'error': str(r['error'])[:120]}; continue
            heads = {}
            for t in (r.get('taxes') or []):
                if t.get('due'):
                    k = '%s [%s]' % (str(t.get('tax') or '')[:40], t.get('oecd') or '')
                    heads[k] = heads.get(k, 0) + t['due']
            st, by = _statuses(r)
            if j in docs and o.get('kbase') and o['kbase'].get('total') == r.get('total') and o['kbase'].get('byOecd') == r.get('byOecd'):
                st['4400'] = 'not modelled'   # documents[] not read by this model (XB7 probe 29 Nov: read only in DOC_READERS); never a 0 duty
            res[i] = {'total': r.get('total') or 0, 'benefits': r.get('benefits') or 0, 'currency': r.get('currency'), 'heads': heads,
                      'unsupported': [str(u)[:100] for u in (r.get('unsupported') or [])][:3], 'kind': case_kind(cases[i]), 'by_oecd': by, 'status': st}
    return res


def run_cases(cc, year, cases, bundle=BUNDLE, chunk=200):
    """household cases: unchanged (_run_households). Any case with a "kind" other than household goes through _run_kinds."""
    if any('extra' in c for c in cases): cases = [_flat(c) for c in cases]
    if any(case_kind(c) != 'household' for c in cases):
        try: os.nice(15)
        except Exception: pass
        os.makedirs(RUNDIR, exist_ok=True)
        return _run_kinds(cc, year, cases, bundle, chunk)
    return _run_households(cc, year, cases, bundle, chunk)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3 or a[0] in ('-h', '--help'):
        print(__doc__); sys.exit(0 if a and a[0] in ('-h', '--help') else 2)
    print(json.dumps(run_cases(a[0], int(a[1]), json.load(open(a[2]))), indent=1))
