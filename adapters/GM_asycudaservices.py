"""The Gambia: GRA ASYCUDA World Customs Tax Simulator (IM 4 clearance for home use).
Calculator URL: https://asycuda.gra.gm/asyworld/public/services?form=sim
Live API: POST https://asycuda.gra.gm/asyworld/tax/sim
Headings:
- 5121: Import duty (01) + Processing fee (22) + Single Window fee (39) + AU levy (14) + ECOWAS levy (11), GMD
- 5111: Import VAT (06), GMD
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
import _fixed as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch

ID = 'GM_asycudaservices'
URL = 'https://asycuda.gra.gm/asyworld/public/services?form=sim'
API = 'https://asycuda.gra.gm/asyworld/tax/sim'
HDR = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'Origin': 'https://asycuda.gra.gm',
    'Referer': URL,
}

META = {
    'id': ID,
    'country': 'GM',
    'tax': 'The Gambia customs duty, levies, fees, and import VAT simulator (GRA ASYCUDA World)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'supply',
    'points': True,
    'currency': 'GMD',
    'headings': {
        '5121': 'Import duty + Processing fee + Single Window fee + AU levy + ECOWAS levy, GMD',
        '5111': 'Import Value Added Tax (15%), GMD',
    },
    'families': [
        {'name': 'hs8517130000_cn_10pct_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs8517130000_sn_ecolevy_10pct_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs6105100000_cn_20pct_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs8541430000_cn_0pct_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
    ],
}

INPUTS = {
    'modelCode': 'IM 4 (clearance for home use)',
    'comCode': 'HS 10-digit tariff code (8517130000 smartphones, 6105100000 cotton shirts, 8541430000 solar panels)',
    'procCode': '4000 / 000 (CLEARANCE FOR HOME USE)',
    'prefCode': 'empty or ECOLEVY',
    'cooCode': 'CN or SN',
    'curCode': 'GMD (curRate 1)',
    'invoiceValue': 'CIF value in GMD',
}


def _num(x):
    return float(str(x or '0').replace(',', '').strip())


def _query(code, coo, pref, cif):
    def _do():
        payload = {
            'sadGen': {
                'modelCode': 'IM 4',
                'modelDescription': '',
                'coeCode': '',
                'coeDescription': '',
                'globalTaxes': [],
                'totalTaxes': [],
            },
            'sadItems': [{
                'rank': '1',
                'comCode': code,
                'comDescription': '',
                'procCode': '4000',
                'additionalCode': '000',
                'procDescription': 'CLEARANCE FOR HOME USE',
                'prefCode': pref,
                'prefDescription': '',
                'cooCode': coo,
                'cooDescription': '',
                'clpCode': coo,
                'clpDescription': '',
                'invoiceValue': str(cif),
                'curCode': 'GMD',
                'curDescription': '',
                'curRate': '1',
                'ncyValue': str(cif),
                'netWeight': '10',
                'supQty': '10',
                'uomCode': '',
                'uomDescription': '',
                'itemTaxes': [],
            }],
        }
        st, b = fetch(API, method='POST', data=json.dumps(payload), headers=HDR)
        if st != 200:
            raise RuntimeError(f'tax/sim HTTP {st}')
        data = json.loads(b.decode('utf-8'))
        if not data or not data.get('sadItems'):
            raise RuntimeError(f'tax/sim empty response: {str(b)[:120]}')
        return b

    def _parse(b):
        data = json.loads(b.decode('utf-8'))
        taxes = data['sadItems'][0].get('itemTaxes') or []
        d5121 = 0.0
        d5111 = 0.0
        for row in taxes:
            tt = str(row.get('taxType') or '').strip()
            if tt == 'TOTAL':
                continue
            amt = _num(row.get('taxAmount'))
            if tt == '06':
                d5111 += amt
            else:
                d5121 += amt
        return {
            '5121': round(d5121, 2),
            '5111': round(d5111, 2),
        }

    return cached(ID, {'code': code, 'coo': coo, 'pref': pref, 'cif': cif}, _do, _parse)['outputs']


def points():
    pts = []
    specs = [
        ('hs8517130000_cn_10pct_vat15', '8517130000', 'CN', ''),
        ('hs8517130000_sn_ecolevy_10pct_vat15', '8517130000', 'SN', 'ECOLEVY'),
        ('hs6105100000_cn_20pct_vat15', '6105100000', 'CN', ''),
        ('hs8541430000_cn_0pct_vat15', '8541430000', 'CN', ''),
    ]
    for fam, code, coo, pref in specs:
        for val in [500, 1000, 5000, 10000]:
            out = _query(code, coo, pref, val)
            pts.append(F.pt(
                fam,
                {'kind': 'supply', 'good': 'other', 'net': val},
                val,
                out,
            ))
    return F.number(pts)


_run_pt = F.runner(ID, points)


def run(case):
    return _run_pt(case)
