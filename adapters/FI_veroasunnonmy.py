"""Finland: Verohallinto Capital Gains Tax Calculator for Dwelling Sale (Asunnon myyntivoiton verolaskuri, 2026).
Page: https://www.vero.fi/henkiloasiakkaat/omaisuus/asunnon-myynti/asunnon-myyntivoiton-verolaskuri/
API:  https://www.vero.fi/api/calculate/capitalgaintax
Statute: Tuloverolaki (1535/1992) § 46 (actual cost vs 20%/40% deemed acquisition cost), § 124 (30% up to EUR 30,000, 34% above).
Heading: 1100:Luovutusvoittovero (model gap: FI Lean model does not compute capital gains tax).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'FI_veroasunnonmy'
PAGE_URL = 'https://www.vero.fi/henkiloasiakkaat/omaisuus/asunnon-myynti/asunnon-myyntivoiton-verolaskuri/'
API_URL = 'https://www.vero.fi/api/calculate/capitalgaintax'
HEAD = '1100:Luovutusvoittovero (pääomatulo) (real es'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Luovutusvoittovero (Capital gains tax on sale of dwelling)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'points': True,
    'case_kind': 'household',
    'currency': 'EUR',
    'url': PAGE_URL,
    'headings': {
        HEAD: 'Luovutusvoittovero (Capital gains tax on dwelling sale, EUR)',
    },
    'families': [
        {
            'name': 'real_cost_under_10yr',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'acquisitionPrice': 100000, 'dateOfAcquisition': '2020-01-01'}},
            'edges': [100000, 130000],
        },
        {
            'name': 'deemed_cost_under_10yr',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'acquisitionPrice': 20000, 'dateOfAcquisition': '2020-01-01'}},
            'edges': [100000],
        },
        {
            'name': 'deemed_cost_over_10yr',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'acquisitionPrice': 50000, 'dateOfAcquisition': '2010-01-01'}},
            'edges': [125000],
        },
    ],
    'law_urls': ['https://www.finlex.fi/fi/lainsaadanto/1992/1535'],
}

INPUTS = {
    'transferPrice': 'extra.transferPrice (sale price EUR)',
    'acquisitionPrice': 'extra.acquisitionPrice (purchase price EUR)',
    'dateOfAcquisition': 'extra.dateOfAcquisition (YYYY-MM-DD)',
    'dateOfSale': 'extra.dateOfSale (YYYY-MM-DD, default 2026-06-01)',
    'costs': 'extra.assetTransferTax / acquisitionCosts / renovationCosts / saleCosts',
}


def run(case):
    extra = case.get('extra') or {}
    transfer_price = int(round(float(extra.get('transferPrice', case.get('wages', 0)) or 0)))
    acq_price = int(round(float(extra.get('acquisitionPrice', 100000) or 0)))
    date_acq = str(extra.get('dateOfAcquisition', '2020-01-01'))
    date_sale = str(extra.get('dateOfSale', '2026-06-01'))
    tax = int(round(float(extra.get('assetTransferTax', 0) or 0)))
    acq_costs = int(round(float(extra.get('acquisitionCosts', 0) or 0)))
    reno_costs = int(round(float(extra.get('renovationCosts', 0) or 0)))
    paid_loan = int(round(float(extra.get('paidFundedLoan', 0) or 0)))
    sale_costs = int(round(float(extra.get('saleCosts', 0) or 0)))

    key = {
        'dateOfSale': date_sale,
        'dateOfAcquisition': date_acq,
        'acquisitionPrice': acq_price,
        'transferPrice': transfer_price,
        'assetTransferTax': tax,
        'acquisitionCosts': acq_costs,
        'renovationCosts': reno_costs,
        'paidFundedLoan': paid_loan,
        'saleCosts': sale_costs,
    }
    qs = '&'.join(f"{k}={v}" for k, v in key.items())
    url = f"{API_URL}?{qs}"

    def do_fetch():
        st, body = fetch(url)
        if st != 200:
            raise FetchError(f"HTTP {st} from Vero capitalgaintax API")
        return body

    def do_parse(body):
        d = json.loads(body.decode('utf-8'))
        rc_tax = float(d.get('rc_TaxAmount', 0.0))
        ca_tax = float(d.get('ca_TaxAmount', 0.0))
        due = min(rc_tax, ca_tax)
        return {HEAD: round(due, 2)}

    return cached(ID, key, do_fetch, do_parse)


def points():
    specs = [
        ('real_cost_under_10yr', 100000, '2020-01-01', [90000, 100000, 110000, 130000, 150000, 200000], [100000, 130000]),
        ('deemed_cost_under_10yr', 20000, '2020-01-01', [50000, 100000, 150000, 200000], [100000]),
        ('deemed_cost_over_10yr', 50000, '2010-01-01', [80000, 125000, 150000, 200000], [125000]),
    ]
    pts = []
    for fam, acq_p, date_acq, prices, edges in specs:
        ay, am, _ = (int(x) for x in date_acq.split('-'))
        sy, sm, _ = (int(x) for x in '2026-06-01'.split('-'))
        held_months = max(0, (sy - ay) * 12 + (sm - am))
        for tp in prices:
            case = {
                'age': 40, 'married': False, 'children': [], 'wages': 0,
                'extra': {'transferPrice': tp, 'acquisitionPrice': acq_p, 'dateOfAcquisition': date_acq, 'dateOfSale': '2026-06-01'},
                'ext': {'disposals': [{'kind': 'realEstate', 'proceeds': tp, 'cost': acq_p, 'heldMonths': held_months, 'mainHome': False}]},
            }
            res = run(case)
            pts.append({
                'family': fam,
                'case': case,
                'amount': tp,
                'outputs': res['outputs'],
                'edges': edges,
            })
    return pts
