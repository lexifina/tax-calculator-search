"""Ireland: Revenue Local Property Tax (LPT) Calculator 2026-2030 (JSON API).

Official source: Revenue Commissioners (lpt.revenue.ie)
URL: https://lpt.revenue.ie/lpt-web/reckoner/lpt.html?locale=en
API: https://lpt.revenue.ie/lpt-web/screens/calculation
Statute: Finance (Local Property Tax) Act 2012 as amended by Finance (Local Property Tax and Other Provisions) Act 2025.
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'IE_lptlpthtml'
URL = 'https://lpt.revenue.ie/lpt-web/reckoner/lpt.html?locale=en'
API = 'https://lpt.revenue.ie/lpt-web/screens/calculation'

BANDS = [
    (1, 240000),
    (2, 240001),
    (2, 315000),
    (3, 420000),
    (5, 630000),
    (8, 945000),
    (11, 1260000),
    (12, 1365000),
    (15, 1680000),
    (19, 2100000),
    (-1, 2200000),
    (-1, 3000000),
    (-1, 5000000),
]

EDGES = [240000, 315000, 420000, 525000, 630000, 735000, 840000, 945000,
         1050000, 1155000, 1260000, 1365000, 1470000, 1575000, 1680000,
         1785000, 1890000, 1995000, 2100000]

META = {
    'id': ID,
    'country': 'IE',
    'tax': 'Local Property Tax (Revenue, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'headings': {
        '4100': 'Local Property Tax (2026), EUR',
    },
    'families': [
        {'name': 'national_basic'},
        {'name': 'carlow_laf15'},
    ],
    'edges': EDGES,
    'law_urls': [URL],
    'law_keywords': ['Local Property Tax', 'Finance (Local Property Tax) Act 2012', 'valuation bands 2026-2030'],
}

INPUTS = {
    'band': '2026-2030 valuation band (1..19, or -1 for > EUR 2,100,000)',
    'userSuppliedValuation': 'property market value at 1 November 2025 (EUR)',
    'localAuthority': '01 (Carlow, +15% LAF); grossTaxDue gives national basic rate (0% LAF)',
    'periodStartDate': '01/01/2026',
}


def points():
    pts = []
    for fam, laf_bp, mode in (('national_basic', 0, 'basic'), ('carlow_laf15', 1500, 'laf')):
        for band, val in BANDS:
            case = {
                'ext': {
                    'assets': [{'kind': 'home', 'value': val, 'assessed': val}],
                    'lptAdjustmentBp': laf_bp,
                },
                'lpt_band': band,
                'lpt_val': val,
                'lpt_mode': mode,
            }
            pts.append({
                'family': fam,
                'case': case,
                'amount': val,
                'edges': EDGES,
            })
    return pts


def _query_bytes(band, val):
    params = {
        'localAuthority': '01',
        'band': str(band),
        'userSuppliedValuation': str(val) if band == -1 else '0',
        'periodStartDate': '01/01/2026',
    }
    url = API + '?' + urllib.parse.urlencode(params)
    status, body = fetch(url)
    if status != 200:
        raise FetchError(f'HTTP {status} from {url}')
    return body


def _parse(body, mode):
    data = json.loads(body.decode('utf-8'))
    calc = data['calculation']
    if mode == 'basic':
        amt = float(calc['lafAmounts']['grossTaxDue'])
    else:
        amt = float(calc['propertyTaxDue'])
    return {'4100': round(amt, 2)}


def run(case):
    band = int(case['lpt_band'])
    val = int(case['lpt_val'])
    mode = case.get('lpt_mode', 'basic')
    return cached(ID, {'band': band, 'val': val}, lambda: _query_bytes(band, val), lambda b: _parse(b, mode))
