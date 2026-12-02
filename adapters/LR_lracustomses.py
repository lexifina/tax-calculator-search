"""Liberia: Liberia Revenue Authority (LRA) Customs Estimator.
Calculator URL: https://www.lra.gov.lr/customs-estimator/
Live API: POST https://www.lra.gov.lr/wp-json/lra-customs/v1/estimate
Headings:
- 5121: Import duty + Customs user fee (1.5%) + ECOWAS trade levy (0.5%), USD
- 5111: Goods and services tax (GST 13%), USD
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
import _fixed as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch

ID = 'LR_lracustomses'
URL = 'https://www.lra.gov.lr/customs-estimator/'
API = 'https://www.lra.gov.lr/wp-json/lra-customs/v1/estimate'
HDR = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'Origin': 'https://www.lra.gov.lr',
    'Referer': URL,
}

META = {
    'id': ID,
    'country': 'LR',
    'tax': 'Liberia customs duty, fees, and import GST estimator (LRA)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'supply',
    'points': True,
    'currency': 'USD',
    'headings': {
        '5121': 'Import duty + Customs user fee (1.5%) + ECOWAS trade levy (0.5%), USD',
        '5111': 'Goods and services tax (GST 13%), USD',
    },
    'families': [
        {'name': 'hs8517130000_outside_10pct_gst13', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs8517130000_ecowas_10pct_gst13', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs6105100000_outside_20pct_gst13', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs8541430000_outside_0pct_gst13', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
    ],
}

INPUTS = {
    'code': 'HS 10-digit tariff code (8517130000 smartphones, 6105100000 cotton shirts, 8541430000 solar panels)',
    'kind': 'goods',
    'value_mode': 'cif',
    'cif': 'CIF customs value in USD',
    'port': 'freeport',
    'origin': 'outside or ecowas',
    'import_date': '2026-06-15',
    'beneficiary': 'none',
}


def _query(code, origin, cif):
    def _do():
        payload = {
            'code': code,
            'kind': 'goods',
            'value_mode': 'cif',
            'cif': str(cif),
            'port': 'freeport',
            'origin': origin,
            'import_date': '2026-06-15',
            'beneficiary': 'none',
        }
        st, b = fetch(API, method='POST', data=json.dumps(payload), headers=HDR)
        if st != 200:
            raise RuntimeError(f'estimate HTTP {st}')
        return b

    def _parse(b):
        data = json.loads(b.decode('utf-8'))
        if not data.get('ok'):
            raise RuntimeError(f'estimate not ok: {str(data)[:120]}')
        d5121 = 0.0
        d5111 = 0.0
        for line in data.get('lines') or []:
            lbl = (line.get('label') or '').lower()
            amt = float(line.get('amount') or 0.0)
            if lbl.startswith('goods and services tax'):
                d5111 += amt
            else:
                d5121 += amt
        return {
            '5121': round(d5121, 2),
            '5111': round(d5111, 2),
        }

    return cached(ID, {'code': code, 'origin': origin, 'cif': cif, 'date': '2026-06-15'}, _do, _parse)['outputs']


def points():
    pts = []
    specs = [
        ('hs8517130000_outside_10pct_gst13', '8517130000', 'outside'),
        ('hs8517130000_ecowas_10pct_gst13', '8517130000', 'ecowas'),
        ('hs6105100000_outside_20pct_gst13', '6105100000', 'outside'),
        ('hs8541430000_outside_0pct_gst13', '8541430000', 'outside'),
    ]
    for fam, code, orig in specs:
        for val in [500, 1000, 5000, 10000]:
            out = _query(code, orig, val)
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
