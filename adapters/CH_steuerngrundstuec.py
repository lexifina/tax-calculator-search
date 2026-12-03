"""Switzerland: Kanton Luzern Grundstückgewinnsteuer-Kalkulator (steuern.lu.ch).
Kind live-form (ASP.NET WebForms POST to grundstueckgewinnsteuer).
case_kind transfer (OECD 1100:Grundstückgewinnsteuer).
Computes cantonal/municipal real estate capital gains tax in Canton Lucerne (LU) for tax year 2026."""
import os, sys, re, html, math, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CH_steuerngrundstuec'
URL = 'https://steuern.lu.ch/steuererklaerung/kalkulatoren/kalkulatoren_natuerliche_personen/grundstueckgewinnsteuer'
YEAR_VAL = '25'  # 2026

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Kanton Luzern Grundstückgewinnsteuer',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'live-form',
    'case_kind': 'transfer',
    'currency': 'CHF',
    'headings': {'1100:Grundstückgewinnsteuer': 'Grundstückgewinnsteuer (Kanton Luzern, CHF)'},
    'range': [10000, 2500000],
    'step': 100000,
    'families': [
        {
            'name': 'hold_7y_standard',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 7.0},
            'edges': [10000, 12999, 13000, 13001, 25000, 50000, 150000, 500000, 2096800, 2096900, 2500000],
        },
        {
            'name': 'hold_lt1y_plus50',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 0.5},
            'edges': [12999, 13000, 13001, 50000, 250000, 2500000],
        },
        {
            'name': 'hold_1to2y_plus40',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 1.5},
            'edges': [13000, 25000, 50000, 200000],
        },
        {
            'name': 'hold_2to3y_plus30',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 2.5},
            'edges': [13000, 50000, 200000],
        },
        {
            'name': 'hold_4to5y_plus10',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 4.5},
            'edges': [13000, 50000, 200000],
        },
        {
            'name': 'hold_9to10y_minus1',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 9.5},
            'edges': [13000, 50000, 200000],
        },
        {
            'name': 'hold_19to20y_minus11',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 19.5},
            'edges': [13000, 50000, 200000, 1000000],
        },
        {
            'name': 'hold_gt33y_minus25',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'LU', 'holding_years': 35.0},
            'edges': [12999, 13000, 13001, 50000, 200000, 2500000],
        },
    ],
    'notes': (
        'Official Canton Lucerne real estate capital gains tax calculator (2026, ddlJahr=25). '
        'Posts taxable gain (passed via price in transfer property case) and holding-period bracket (ddlBesitzdauer) '
        'to the ASP.NET WebForms endpoint.'
    ),
}

_HIDDEN = None


def _get_hidden():
    global _HIDDEN
    if _HIDDEN is not None:
        return _HIDDEN
    st, body = fetch(URL)
    if st != 200:
        raise FetchError(f'GET {URL} returned {st}')
    text = body.decode('utf-8', 'replace') if isinstance(body, bytes) else body
    hidden = {}
    for k in ('__VIEWSTATE', '__VIEWSTATEGENERATOR', '__EVENTVALIDATION'):
        m = re.search(rf'name="{k}"[^>]*value="([^"]*)"', text)
        if m:
            hidden[k] = html.unescape(m.group(1))
    if '__VIEWSTATE' not in hidden:
        raise FetchError('Missing __VIEWSTATE on steuern.lu.ch form')
    _HIDDEN = hidden
    return hidden


def _holding_option(h):
    if h < 1.0:
        return '1'
    if h < 2.0:
        return '2'
    if h < 3.0:
        return '3'
    if h < 4.0:
        return '4'
    if h < 5.0:
        return '5'
    if h <= 9.0:
        return '6'
    if h <= 33.0:
        return str(int(math.ceil(h)) - 3)
    return '31'


def run(case):
    gain = int(round(float(case.get('price', case.get('gain', case.get('amount', 0))))))
    h = float(case.get('holding_years', 7.0))
    bd = _holding_option(h)
    inp = {'year': '2026', 'gain': gain, 'ddlBesitzdauer': bd}

    def _get():
        hidden = _get_hidden()
        form = {
            '__EVENTTARGET': 'maincontent_1$btnSubmit',
            '__EVENTARGUMENT': '',
            'maincontent_1$ddlJahr': YEAR_VAL,
            'maincontent_1$txtGrundstuecksgewinn': str(gain),
            'maincontent_1$ddlBesitzdauer': bd,
            'maincontent_1$txtName2': '',
        }
        form.update(hidden)
        data = urllib.parse.urlencode(form).encode('utf-8')
        st, body = fetch(URL, method='POST', data=data, headers={'Content-Type': 'application/x-www-form-urlencoded'})
        if st != 200:
            raise FetchError(f'POST {URL} returned {st}')
        text = body.decode('utf-8', 'replace') if isinstance(body, bytes) else body
        m = re.search(r'<input[^>]*id="maincontent_1_txtTotal"[^>]*>', text)
        if not m:
            raise FetchError('Missing maincontent_1_txtTotal in response')
        mv = re.search(r'value="([^"]*)"', m.group(0))
        val_str = html.unescape(mv.group(1)).strip() if mv else '0'
        return json.dumps({'raw_total': val_str}).encode('utf-8')

    def _parse(raw):
        res = json.loads(raw.decode('utf-8'))
        s = (res.get('raw_total') or '0').replace("'", '').replace('\u2019', '').replace(' ', '').strip()
        val = float(s) if s else 0.0
        return {'1100:Grundstückgewinnsteuer': round(val, 2)}

    return cached(ID, inp, _get, _parse)


def snap(x):
    return int(round(float(x)))
