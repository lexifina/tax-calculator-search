"""Finland: Vero Hushållsavdragsräknare 2026–2027 (household expense tax credit, SV page).
Live API: https://www.vero.fi/api/calculate/householdExpense2022
Page URL: https://www.vero.fi/sv/privatpersoner/avdrag/hushallsavdrag/hushallsavdragsraknare/
Heading 1100:kotitalousvahennys (personal income tax credit; model gap: FI model does not compute household credit).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'FI_verohushallsav'
PAGE_URL = 'https://www.vero.fi/sv/privatpersoner/avdrag/hushallsavdrag/hushallsavdragsraknare/'
API_URL = 'https://www.vero.fi/api/calculate/householdExpense2022'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'hushållsavdrag / kotitalousvähennys (household expense tax credit)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'points': True,
    'case_kind': 'household',
    'currency': 'EUR',
    'url': PAGE_URL,
    'headings': {
        '1100:kotitalousvahennys': 'Hushållsavdrag / kotitalousvähennys (household expense tax credit, EUR)',
    },
    'families': [
        {
            'name': 'maintenance_modernisation_40pct',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'expense_type': 'maintenance'}},
        },
        {
            'name': 'household_nursing_40pct',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'expense_type': 'nursing'}},
        },
        {
            'name': 'oil_heating_60pct',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'extra': {'expense_type': 'oil'}},
        },
    ],
    'range': [0, 10000],
    'step': 500,
}

INPUTS = {
    'expense': 'extra.expense (or wages in synthetic sweep)',
    'expense_type': 'extra.expense_type (maintenance / nursing -> 40%, max 2100; oil -> 60%, max 3500)',
    'treshold': '150 EUR own-risk threshold (självrisk / omavastuu)',
}


def run(case):
    extra = case.get('extra') or {}
    expense = float(extra.get('expense', case.get('wages', 0)) or 0)
    exp_type = extra.get('expense_type', 'maintenance')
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
    for fam, exp_type, amounts, edges in [
        ('maintenance_modernisation_40pct', 'maintenance', [0, 300, 375, 500, 1000, 2500, 5625, 7000], [375, 5625]),
        ('household_nursing_40pct', 'nursing', [375, 1500, 5625], [375, 5625]),
        ('oil_heating_60pct', 'oil', [250, 1000, 3000, 6083, 7000], [250, 6083]),
    ]:
        for exp in amounts:
            case = {
                'age': 40, 'married': False, 'children': [], 'wages': 50000,
                'extra': {'expense': exp, 'expense_type': exp_type},
            }
            res = run(case)
            pts.append({
                'family': fam,
                'case': case,
                'amount': exp,
                'outputs': res['outputs'],
                'edges': edges,
            })
    return pts
