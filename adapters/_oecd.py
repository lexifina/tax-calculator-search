"""OECD Taxing Wages adapter core, shared by every <CC>_oecd.py (OECD.CTP.TPS, DSD_TAX_WAGES_COU@DF_TW_COU 2.1, SDMX csv).
Taxing Wages = the official income tax, employee social contributions and benefits that each government supplies for standard
households at set shares of the average wage (AW). Figures exist ONLY at those points, so META['points'] is True and sweep.py
uses points() as its case grid (no 120 synthetic cases).

One request per country, saved at
raw/<CC>_oecd/oecd_<ISO3>.csv and re-read from there (refetched after CALC_MAX_AGE_DAYS, default 30).
  AW          = GEBT (gross earnings) of 'single, no children, 100 % of AW' in national currency
  household   = (type, principal share of AW, spouse share) -> our model's inputs
      S_C0  -> wages, single, no children              S_C2 -> single with 2 children (lone parent)
      C_C0 / C_C2 -> married; the spouse's wages are AW67 / AW100 or 0 (NOEARN_UNEMP, a one-earner couple)
      children are two, aged 4 and 6; both adults are 40
  1100 (income tax)        = CGITFP (central income tax finally paid, after credits) + SLT (state and local income taxes);
                             fallback IT_TW (% of labour cost) x LC
  2100 (employee social)   = EECSSC (employees' compulsory social security contributions); fallback EESSC % x LC
Cash transfers (CT, family benefits) are NOT in the headings; the OECD gives income tax net of tax credits only.
Year: 2025, else 2024 where 2025 has no gross-earnings point for the country (fixed in the thin adapter at write time)."""
import os, sys, csv, io, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import RAW
import net
from net import fetch, FetchError

BASE = 'https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_TAX_WAGES_COU@DF_TW_COU,2.1/%s.......?startPeriod=2024&endPeriod=2025&dimensionAtObservation=AllDimensions&format=csvfilewithlabels'
LAW = {'AT': 'https://www.ris.bka.gv.at/'}
SHARE = {'AW67': 0.67, 'AW100': 1.0, 'AW167': 1.67, 'NOEARN_UNEMP': 0.0, '_Z': 0.0}
KIDS = [4, 6]
_MEM = {}


def url(iso3): return BASE % iso3


def _path(cc, iso3): return '%s/%s_oecd/oecd_%s.csv' % (RAW, cc, iso3)


MEASURES = 'CGITFP+SLT+EECSSC+GEBT+LC+IT_TW+EESSC+CGITLETC'
BULK = 'https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_TAX_WAGES_COU@DF_TW_COU,2.1/.' + MEASURES + '.......?startPeriod=2024&endPeriod=2025&dimensionAtObservation=AllDimensions&format=csvfilewithlabels'
ISO2 = {}   # filled by make(): iso3 -> cc


def fetch_all():
    """ONE request for every country (the OECD allows only about 20 data queries an hour per address, so a per-country
    request does not scale): all countries, only the measures used here; split into raw/<CC>_oecd/oecd_<ISO3>.csv."""
    st, b = fetch(BULK, headers={'Accept': 'application/vnd.sdmx.data+csv; charset=utf-8'})
    if st != 200 or b'OBS_VALUE' not in b[:6000]: raise FetchError('OECD HTTP %s' % st)
    rs = list(csv.reader(io.StringIO(b.decode('utf-8-sig', 'replace'))))
    hdr, i = rs[0], rs[0].index('REF_AREA')
    by = {}
    for r in rs[1:]: by.setdefault(r[i], []).append(r)
    for iso3, rr in by.items():
        cc = ISO2.get(iso3)
        if not cc: continue
        p = _path(cc, iso3)
        if os.path.exists(p) and time.time() - os.path.getmtime(p) < 30 * 86400: continue   # keep a fresh country file as it was fetched
        os.makedirs(os.path.dirname(p), exist_ok=True)
        w = io.StringIO(); cw = csv.writer(w, lineterminator='\n'); cw.writerow(hdr); cw.writerows(rr)
        open(p + '.tmp', 'w', encoding='utf-8').write(w.getvalue()); os.replace(p + '.tmp', p)


def rows(cc, iso3):
    """The country's rows (list of dict), from raw/ or, once, the all-country request."""
    p = _path(cc, iso3)
    maxage = float(os.environ.get('CALC_MAX_AGE_DAYS', '30')) * 86400
    if os.path.exists(p) and not (time.time() - os.path.getmtime(p) > maxage and not net.NONET):
        pass
    else:
        fetch_all()
        if not os.path.exists(p): raise FetchError('OECD has no table for %s' % iso3)
    key = (p, os.path.getmtime(p))
    if key not in _MEM:
        _MEM[key] = list(csv.DictReader(io.StringIO(open(p, encoding='utf-8-sig', errors='replace').read())))
    return _MEM[key]


def table(rs, year):
    """{(hh, principal, spouse, civil): {measure: value}} for the year, national currency (XDC) plus the % measures."""
    d = {}
    for x in rs:
        if x['TIME_PERIOD'] != str(year) or x['OBS_VALUE'] in ('', None): continue
        try: v = float(x['OBS_VALUE'])
        except ValueError: continue
        k = (x['HOUSEHOLD_TYPE'], x['INCOME_PRINCIPAL'], x['INCOME_SPOUSE'], x['CIVIL_STATUS'])
        d.setdefault(k, {})[x['MEASURE'] + ('' if x['UNIT_MEASURE'] == 'XDC' else '%')] = v
    return d


def pick_year(rs):
    for y in (2025, 2024):
        if table(rs, y).get(('S_C0', 'AW100', '_Z', '_Z'), {}).get('GEBT') is not None: return y
    return None


def family_of(hh, sp):
    n = hh.split('_C')[1]
    if hh.startswith('S'): return 'single' if n == '0' else 'lone_parent_%sc' % n
    return 'couple_%s_%sc' % ('1earner' if SHARE.get(sp, 1) == 0 else '2earner', n)


def outputs(m):
    it = m.get('CGITFP')
    if it is not None: it += m.get('SLT', 0.0)
    elif m.get('IT_TW%') is not None and m.get('LC') is not None: it = m['IT_TW%'] / 100.0 * m['LC']
    ss = m.get('EECSSC')
    if ss is None and m.get('EESSC%') is not None and m.get('LC') is not None: ss = m['EESSC%'] / 100.0 * m['LC']
    if it is None or ss is None: return None
    return {'1100': round(it, 2), '2100': round(ss, 2)}


def households(cc, iso3, year):
    t = table(rows(cc, iso3), year)
    aw = t[('S_C0', 'AW100', '_Z', '_Z')]['GEBT']
    out = []
    for (hh, ip, isp, civ), m in sorted(t.items()):
        if ip not in SHARE or isp not in SHARE or m.get('GEBT') is None: continue
        o = outputs(m)
        if o is None: continue
        w1, w2 = round(aw * SHARE[ip]), (round(aw * SHARE[isp]) if hh.startswith('C') else 0)
        if abs(w1 + w2 - m['GEBT']) > 2: continue          # the OECD's own gross does not match the shares: skip, never guess
        case = {'age': 40, 'wages': w1}
        if hh.startswith('C'): case['married'] = True; case['spouse'] = {'wages': w2}
        if not hh.endswith('C0'): case['children'] = KIDS
        out.append({'family': family_of(hh, isp), 'case': case, 'amount': w1 + w2, 'outputs': o, 'hh': '%s %s/%s' % (hh, ip, isp)})
    return out


def _k(case): return (int(round(case['wages'])), int(round((case.get('spouse') or {}).get('wages', 0))), len(case.get('children') or []), bool(case.get('married')))


def make(cc, iso3, currency, year, law_urls=None):
    """-> META, INPUTS, points, run, snap for the thin adapter."""
    ID = '%s_oecd' % cc
    ISO2[iso3] = cc
    META = {'id': ID, 'country': cc, 'tax': 'OECD Taxing Wages: income tax and employee social contributions (standard households)',
            'tax_year': str(year), 'model_year': year, 'url': url(iso3), 'kind': 'json-api', 'currency': currency, 'points': True,
            'headings': {'1100': 'CGITFP + SLT (central + state and local income tax, net of credits)', '2100': 'EECSSC (employee compulsory social security contributions)'},
            'families': [{'name': n, 'income_key': 'wages', 'case': {'age': 40}} for n in
                         ('single', 'lone_parent_2c', 'couple_1earner_2c', 'couple_2earner_2c', 'couple_2earner_0c')],
            'range': [1000, 10 ** 9], 'step': 1, 'edges': [], 'law_urls': law_urls or [], 'law_keywords': ['income tax', 'social security', 'contribution']}
    INPUTS = {'HOUSEHOLD_TYPE S_C0 / S_C2 / C_C0 / C_C2': 'married (C_), children [4, 6] (C2 / S_C2), age 40',
              'INCOME_PRINCIPAL AW67 / AW100 / AW167': 'wages = share x the average wage (GEBT of single AW100)',
              'INCOME_SPOUSE AW67 / AW100 / NOEARN_UNEMP': 'spouse.wages = share x the average wage / 0',
              'CGITFP + SLT': 'heading 1100', 'EECSSC': 'heading 2100'}

    def points():
        return [{'family': h['family'], 'case': h['case'], 'amount': h['amount'], 'edges': []} for h in households(cc, iso3, year)]

    def run(case):
        for h in households(cc, iso3, year):
            if _k(h['case']) == _k(case): return {'outputs': h['outputs'], 'raw_file': _path(cc, iso3)}
        raise FetchError('no OECD point for %s' % (_k(case),))

    def snap(x): return int(round(x))
    return META, INPUTS, points, run, snap
