"""Bulgaria: National Revenue Agency (NRA) Health Insurance Calculator (Здравноосигурителни вноски).
Live JSON API used by https://portal.nra.bg/health-insurance-calculator (Angular SPA, route /health-calculator-new).
Endpoint: POST https://portal.nra.bg/api/base/health/calculator.
Computes 12 monthly health insurance contributions for tax year 2026 in EUR (Bulgaria adopted EUR on 2026-01-01)
for a self-insured person (SELF_ET_INSURED, Art. 40(1) p.2 Health Insurance Act), returning principalTotal
(health insurance contributions excluding late-payment interest)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = 'BG_f2portalnrab0'
API_URL = 'https://portal.nra.bg/api/base/health/calculator'
META = {
    'id': ID,
    'country': 'BG',
    'tax': 'Health insurance contributions (self-insured, NRA calculator)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': 'https://portal.nra.bg/health-insurance-calculator',
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'EUR',
    'headings': {'2300': 'principalTotal (annual self-insured health insurance contributions, 8%)'},
    'families': [
        {'name': 'self_insured', 'income_key': 'selfEmployment', 'case': {'age': 35}, 'range': [2400, 48000]},
    ],
    'range': [2400, 48000],
    'step': 12,
    'edges': [6468, 7440, 25344, 26004],
    'note': 'NRA health-insurance-calculator POST /api/base/health/calculator (2026 EUR, principalTotal without interest).',
}
INPUTS = {
    'insuredTaxpayerType': 'SELF_ET_INSURED (Art. 40(1) p.2, self-insured person)',
    'checkedPeriods[].income': 'selfEmployment / 12 for months 1..12 of 2026',
    'insuredIncomeMinimum': 'false (uses declared monthly insurable income)',
    'uninsuredFamilyMember': 'false',
    'output': 'principalTotal (health insurance contribution only; excludes pension/sickness and interest)',
}


def snap(x):
    return int(round(x / 12.0)) * 12


def run(case):
    amt = float(case.get('selfEmployment', 0))
    monthly = round(amt / 12.0, 2)
    key = {'year': 2026, 'type': 'SELF_ET_INSURED', 'monthly': monthly}
    payload = {
        'insuredTaxpayerType': 'SELF_ET_INSURED',
        'uninsuredFamilyMember': False,
        'insuredIncomeMinimum': False,
        'interestDate': '2026-12-31',
        'checkedPeriods': [{'year': 2026, 'month': m, 'income': monthly} for m in range(1, 13)],
    }

    def get():
        st, b = fetch(
            API_URL,
            method='POST',
            data=payload,
            headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
        )
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:200]))
        return b

    def parse(b):
        d = json.loads(b)
        if 'principalTotal' not in d:
            raise ValueError('unexpected response keys: %s' % sorted(d.keys()))
        return {'2300': round(float(d['principalTotal']), 2)}

    return cached(ID, key, get, parse)
