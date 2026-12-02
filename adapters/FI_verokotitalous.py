"""Finland: Vero Kotitalousvähennyslaskuri 2026 (household tax credit).
Live API: https://www.vero.fi/api/calculate/householdExpense2022
Page URL: https://www.vero.fi/henkiloasiakkaat/vahennykset/kotitalousvahennys/kotitalousvahennyslaskuri/
Heading 1100:kotitalousvahennys (personal income tax credit; model gap: FI model does not compute household credit).
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'FI_verokotitalous'
PAGE_URL = 'https://www.vero.fi/henkiloasiakkaat/vahennykset/kotitalousvahennys/kotitalousvahennyslaskuri/'
API_URL = 'https://www.vero.fi/api/calculate/householdExpense2022'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'kotitalousvähennys (household expense tax credit)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'points': True,
    'case_kind': 'household',
    'currency': 'EUR',
    'url': PAGE_URL,
    'headings': {
        '1100:kotitalousvahennys': 'Kotitalousvähennys (household expense tax credit, EUR)',
    },
    'families': [
        {
            'name': 'contractor_standard_40pct',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'expense_type': 'standard'}},
        },
        {
            'name': 'contractor_oil_heating_60pct',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'expense_type': 'oil'}},
        },
    ],
    'range': [0, 10000],
    'step': 500,
    'edges': [375, 5625, 250, 6083],
}

INPUTS = {
    'expense': 'extra.expense (or wages in synthetic sweep)',
    'limit': '2100 (standard) / 3500 (oil heating replacement)',
    'percentage': '40 (standard) / 60 (oil heating replacement)',
    'treshold': '150 EUR own-risk threshold (omavastuu)',
}


def run(case):
    extra = case.get('extra') or {}
    expense = float(extra.get('expense', case.get('wages', 0)) or 0)
    exp_type = extra.get('expense_type', 'standard')
    if exp_type == 'oil':
        limit, pct = 3500, 60
    else:
        limit, pct = 2100, 40
    treshold = 150
    url = f"{API_URL}?expense={int(round(expense))}&limit={limit}&percentage={pct}&treshold={treshold}"
    key = {'expense': int(round(expense)), 'limit': limit, 'percentage': pct, 'treshold': treshold}

    def do_fetch():
        st, body = fetch(url)
        if st != 200:
            raise FetchError(f"HTTP {st} from Vero API")
        return body

    def do_parse(body):
        d = json.loads(body.decode('utf-8'))
        credit = float(d.get('taxCredit', 0.0))
        return {'1100:kotitalousvahennys': round(credit, 2)}

    return cached(ID, key, do_fetch, do_parse)


def points():
    pts = []
    # Standard contractor work (40%, threshold 150, cap 2100 -> zero up to 375, cap at 5625)
    std_expenses = [0, 300, 375, 500, 1000, 2500, 5000, 5625, 7000]
    # Oil-heating replacement (60%, threshold 150, cap 3500 -> zero up to 250, cap at 6083.33)
    oil_expenses = [250, 1000, 3000, 6000, 7000]
    for exp in std_expenses:
        case = {
            'age': 40, 'married': False, 'children': [], 'wages': 50000,
            'extra': {'expense': exp, 'expense_type': 'standard'},
        }
        res = run(case)
        pts.append({
            'family': 'contractor_standard_40pct',
            'case': case,
            'amount': exp,
            'outputs': res['outputs'],
            'edges': [375, 5625],
        })
    for exp in oil_expenses:
        case = {
            'age': 40, 'married': False, 'children': [], 'wages': 50000,
            'extra': {'expense': exp, 'expense_type': 'oil'},
        }
        res = run(case)
        pts.append({
            'family': 'contractor_oil_heating_60pct',
            'case': case,
            'amount': exp,
            'outputs': res['outputs'],
            'edges': [250, 6083],
        })
    return pts
