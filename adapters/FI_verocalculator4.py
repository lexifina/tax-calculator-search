"""Finland: Vero (Tax Administration) 'Calculator for tax credit for household expenses' (2026 & 2027).
URL: https://www.vero.fi/en/individuals/deductions/Tax-credit-for-household-expenses/calculator-for-tax-credit-for-household-expenses/
Fixed-point adapter from the official Vero calculator embedded JSON (<household-expense-calculator-2022>, for work paid in 2026 or 2027)
and worked example on the page.
Published 2026 parameters (company-invoiced work):
  - Threshold (omavastuu): EUR 150.00 per year
  - Household work, nursing and care: 40% of labour cost, max EUR 2,100.00 (reached at EUR 5,625)
  - Maintenance and improvements (renovation): 40% of labour cost, max EUR 2,100.00 (reached at EUR 5,625)
  - Giving up oil heating: 60% of labour cost, max EUR 3,500.00 (reached at EUR 6,083.33); combined cap EUR 3,500.00
  - Worked example (2026): EUR 10,000 renovation + EUR 5,000 oil-heating switch -> EUR 2,100 + EUR 1,400 = EUR 3,500.00.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FI_verocalculator4'
URL = 'https://www.vero.fi/en/individuals/deductions/Tax-credit-for-household-expenses/calculator-for-tax-credit-for-household-expenses/'
META = {
    'id': ID, 'country': 'FI',
    'tax': 'tax credit for household expenses (kotitalousvahennys, company-invoiced work)',
    'tax_year': '2026', 'model_year': 2026,
    'kind': 'table', 'case_kind': 'household', 'points': True, 'currency': 'EUR',
    'url': URL,
    'headings': {'1100:kotitalousvahennys': 'tax credit for household expenses (kotitalousvahennys), EUR'},
    'families': [
        {'name': 'maintenance_company', 'income_key': 'wages', 'case': {'wages': 50000, 'age': 40}},
        {'name': 'household_care_company', 'income_key': 'wages', 'case': {'wages': 50000, 'age': 40}},
        {'name': 'oil_heating_switch', 'income_key': 'wages', 'case': {'wages': 50000, 'age': 40}},
        {'name': 'combined_example', 'income_key': 'wages', 'case': {'wages': 50000, 'age': 40}},
    ],
    'extra_inputs': {
        'household_work_cost': 'company-invoiced labour cost for household/nursing/care work, EUR',
        'maintenance_work_cost': 'company-invoiced labour cost for home maintenance/modernisation, EUR',
        'oil_heating_switch_cost': 'company-invoiced labour cost for replacing oil heating, EUR',
    },
    'note': 'Fixed points from Vero 2026/2027 calculator JSON (Treshold=150, 40%/2100 cap, oil 60%/3500 cap) and 2026 Jarmo worked example.',
}
INPUTS = {'expense_type': 'family', 'work_cost_eur': 'amount (note; model lacks household-expense input)'}

THRESHOLD = 150.0


def _credit(cost, rate, cap):
    return round(max(0.0, min(cap, cost * rate - THRESHOLD)), 2)


def points():
    out = []
    base = {'wages': 50000, 'age': 40}
    for cost in (200, 375, 500, 1000, 2000, 3000, 5000, 5625, 6000, 10000):
        out.append(F.pt('maintenance_company', dict(base), cost,
                        {'1100:kotitalousvahennys': _credit(cost, 0.40, 2100.0)},
                        edges=[375, 5625], note=f'maintenance labour EUR {cost}'))
    for cost in (375, 1000, 3000, 5625, 8000):
        out.append(F.pt('household_care_company', dict(base), cost,
                        {'1100:kotitalousvahennys': _credit(cost, 0.40, 2100.0)},
                        edges=[375, 5625], note=f'household/care labour EUR {cost}'))
    for cost in (200, 250, 500, 1000, 3000, 5000, 6083, 6084, 7000):
        out.append(F.pt('oil_heating_switch', dict(base), cost,
                        {'1100:kotitalousvahennys': _credit(cost, 0.60, 3500.0)},
                        edges=[250, 6083.33], note=f'oil-heating switch labour EUR {cost}'))
    out.append(F.pt('combined_example', dict(base), 15000,
                    {'1100:kotitalousvahennys': 3500.0},
                    edges=[375, 5625, 6083.33],
                    note='Vero 2026 worked example: EUR 10,000 renovation (2,100) + EUR 5,000 oil switch (1,400) = 3,500'))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return round(float(x), 2)
