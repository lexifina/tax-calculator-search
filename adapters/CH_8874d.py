"""Switzerland: ESTV Steuerrechner 2026 (swisstaxcalculator.estv.admin.ch), API_calculateManyCapitalTaxes.
Kind json-api (POST JSON). Computes federal, cantonal, and communal lump-sum pension capital withdrawal tax
(Kapitalleistungssteuer) for 8 Swiss canton capitals (ZH, BE, BS, SG, AG, SO, TG, GR), single and married, no church tax.
OECD heading: 1100 (TaxFed + TaxCanton + TaxCity)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = 'CH_8874d'
URL = 'https://swisstaxcalculator.estv.admin.ch/delegate/ost-integration/v1/lg-proxy/operation/c3b67379_ESTV/API_calculateManyCapitalTaxes'
PAGE_URL = 'https://swisstaxcalculator.estv.admin.ch/'

CANTON_LOC = {
    'ZH': 800000000,  # 8000 Zürich
    'BE': 300000000,  # 3000 Bern
    'BS': 400000000,  # 4000 Basel
    'SG': 900000000,  # 9000 St. Gallen
    'AG': 500000000,  # 5000 Aarau
    'SO': 450000000,  # 4500 Solothurn
    'TG': 850000000,  # 8500 Frauenfeld
    'GR': 700000000,  # 7000 Chur
}

AMTS = [25000, 50000, 100000, 200000, 500000, 1000000]
EDGES = [50000, 100000, 200000, 500000]

FAMILIES = []
for cc in CANTON_LOC:
    FAMILIES.append({'name': '%s_single' % cc, 'income_key': 'capitalWithdrawal',
                     'case': {'age': 65, 'married': False, 'children': [], 'household': {'region': cc}}})
    FAMILIES.append({'name': '%s_married' % cc, 'income_key': 'capitalWithdrawal',
                     'case': {'age': 65, 'married': True, 'children': [], 'household': {'region': cc}}})

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Federal, cantonal and communal lump-sum capital withdrawal tax (ESTV Kapitalleistungssteuer 2026, 8 canton capitals)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'headings': {'1100': 'TaxFed + TaxCanton + TaxCity (no church tax)'},
    'families': FAMILIES,
    'range': [25000, 1000000],
    'step': 1000,
    'edges': EDGES,
    'law_urls': [],
    'law_keywords': ['Kapitalleistungen aus Vorsorge', 'Kapitalleistungssteuer', 'Art. 38 DBG'],
}

INPUTS = {
    'TaxYear': '2026',
    'TaxLocationID / TaxGroupID': 'capital city of household.region (ZH/BE/BS/SG/AG/SO/TG/GR)',
    'Relationship': '1 single, 2 married',
    'Age1 / Age2': '65 (age 65 avoids non-employed AHV/IV/EO)',
    'Confession1 / Confession2': '5 / 5 (married) or 5 / 0 (single) — no church tax',
    'Capital': 'household.capitalWithdrawal (lump-sum capital benefit CHF)',
}


def snap(x):
    return int(round(x))


def points():
    pts = []
    for cc in CANTON_LOC:
        for married in (False, True):
            fam = '%s_%s' % (cc, 'married' if married else 'single')
            for amt in AMTS:
                pts.append({
                    'family': fam,
                    'case': {
                        'age': 65,
                        'married': married,
                        'children': [],
                        'household': {'region': cc, 'capitalWithdrawal': amt},
                    },
                    'amount': amt,
                    'edges': EDGES,
                })
    return pts


def run(case):
    hh = case.get('household') or {}
    cc = hh.get('region', 'ZH')
    loc = CANTON_LOC[cc]
    married = bool(case.get('married'))
    age = int(case.get('age', 65))
    amt = int(round(hh.get('capitalWithdrawal', case.get('capitalWithdrawal', 0))))
    body = {
        'SimKey': None,
        'TaxYear': 2026,
        'TaxGroupID': loc,
        'TaxLocationID': loc,
        'Relationship': 2 if married else 1,
        'Age1': age,
        'Age2': age if married else 0,
        'Confession1': 5,
        'Confession2': 5 if married else 0,
        'Children': [{'Age': int(a)} for a in case.get('children', [])],
        'Capital': amt,
        'Amount': amt,
        'CapitalAmount': amt,
        'CapitalBenefit': amt,
        'CapitalPayment': amt,
        'CapitalPerformance': amt,
        'CapitalWithdrawal': amt,
        'CapitalPayout': amt,
        'Payment': amt,
        'Payout': amt,
        'Benefit': amt,
        'Revenue1': amt,
        'Revenue': amt,
        'TaxableCapital': amt,
        'Fortune': amt,
        'Sum': amt,
        'LumpSum': amt,
        'CapitalBenefit1': amt,
    }

    def get():
        st, b = fetch(URL, 'POST', body, {'Content-Type': 'application/json', 'Accept': 'application/json'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        data = json.loads(b)
        resp = data.get('response')
        if not isinstance(resp, list) or not resp:
            raise ValueError('unexpected response shape: %r' % (data,))
        r = resp[0]
        got_cc = (r.get('Location') or {}).get('Canton')
        if got_cc and got_cc != cc:
            raise ValueError('canton mismatch: expected %s got %s' % (cc, got_cc))
        total = float(r.get('TaxFed') or 0) + float(r.get('TaxCanton') or 0) + float(r.get('TaxCity') or 0)
        return {'1100': round(total, 2)}

    return cached(ID, body, get, parse)
