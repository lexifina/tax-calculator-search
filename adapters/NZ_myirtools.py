"""New Zealand: Inland Revenue Limited Partnership Loss Deduction Calculator (Route 3 official guide & statute).
Original calculator: https://myir.ird.govt.nz/tools/?LINK=CLCLIMPDED.
Official IRD source (saved in raw/NZ_myirtools/ir7g_2026.txt):
  - https://www.ird.govt.nz/-/media/project/ir/home/documents/forms-and-guides/ir1---ir99/ir7g/ir7g-2026.pdf?modified=20260331190304
    (IR7G Partnership and LTC return guide 2026, March 2026, pp. 33-36 and 42; Income Tax Act 2007 ss HG 11-HG 12)
  - https://www.ird.govt.nz/income-tax/income-tax-for-businesses-and-organisations/income-tax-for-partnerships
Fixed-point adapter: NzTax/Model.lean states 'net income = taxable income (no losses, no deductions modelled), cents'.
The NZ KEPT model does not model limited partnership loss limitation (partner's basis) or loss carry-forwards.
Thus points() is empty and extra_points() records the exact statutory/IR7G partner's basis and allowable deduction schedule.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NZ_myirtools'

META = {
    'id': ID,
    'country': 'NZ',
    'tax': 'Limited partnership loss deduction (partner basis)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'individual',
    'points': True,
    'currency': 'NZD',
    'url': 'https://myir.ird.govt.nz/tools/?LINK=CLCLIMPDED',
    'headings': {
        'partner_basis': "Partner's basis (NZD, ITA 2007 s HG 11)",
        'allowable_deduction': 'Allowable current-year and brought-forward deduction (NZD)',
        'non_allowable_carried_forward': 'Non-allowable deductions carried forward (NZD)',
    },
    'families': [
        {'name': 'limited_partner', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False, 'children': []}},
    ],
    'extra_inputs': {
        'investments': 'Partner investments (capital, loans, guaranteed amounts, ITA 2007 s HG 11(4))',
        'distributions': 'Distributions received by partner (s HG 11(5))',
        'income': 'Partner share of net partnership income and gains (s HG 11(6))',
        'prev_deductions': 'Previous deductions / losses allowed (s HG 11(7))',
        'disallowed_amounts': 'Disallowed amounts (s HG 11(8))',
        'attributed_deductions': 'Current-year attributed partnership deductions/losses',
        'non_allowable_bf': 'Non-allowable deductions brought forward from prior year',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://www.ird.govt.nz/-/media/project/ir/home/documents/forms-and-guides/ir1---ir99/ir7g/ir7g-2026.pdf?modified=20260331190304',
        'snapshot': '2026-03-31',
        'note': 'Official IRD IR7G 2026 guide (pp. 33-36, 42) implementing ITA 2007 ss HG 11-12 partner basis and loss limitation; NZ KEPT model omits losses and deductions.',
    },
}

INPUTS = {
    'investments': 'extra.investments',
    'distributions': 'extra.distributions',
    'income': 'extra.income',
    'prev_deductions': 'extra.prev_deductions',
    'disallowed_amounts': 'extra.disallowed_amounts',
    'attributed_deductions': 'extra.attributed_deductions',
    'non_allowable_bf': 'extra.non_allowable_bf',
}


def compute_lp_loss_deduction(
    investments,
    distributions,
    income,
    prev_deductions,
    disallowed_amounts,
    attributed_deductions,
    non_allowable_bf=0.0,
):
    basis = max(0.0, float(investments) - float(distributions) + float(income) - float(prev_deductions) - float(disallowed_amounts))
    attr = max(0.0, float(attributed_deductions))
    bf = max(0.0, float(non_allowable_bf))
    total_to_claim = attr + bf
    allowable = min(basis, total_to_claim)
    carried_forward = max(0.0, total_to_claim - basis)
    return {
        'partner_basis': round(basis, 2),
        'allowable_deduction': round(allowable, 2),
        'non_allowable_carried_forward': round(carried_forward, 2),
    }


def snap(x):
    return round(x, 2)


def points():
    # NzTax/Model.lean:124: net income = taxable income (no losses, no deductions modelled).
    return []


def extra_points():
    pts = []
    scenarios = [
        # (investments, distributions, income, prev_deductions, disallowed, attributed_deductions, non_allowable_bf)
        (10000, 4000, 3000, 2000, 1000, 4000, 500),  # IR7G 2026 pp.33 & 42: basis = 6000, attr+bf = 4500 -> allow 4500, cf 0
        (10000, 4000, 0, 2000, 1000, 4000, 500),     # IR7G 2026 pp.33 & 42: basis = 3000, attr+bf = 4500 -> allow 3000, cf 1500
        (50000, 10000, 5000, 15000, 0, 40000, 5000), # basis = 30000 -> allow 30000, cf 15000
        (25000, 30000, 0, 0, 0, 10000, 0),           # basis floored at 0 -> allow 0, cf 10000
    ]
    for inv, dist, inc, prev_d, dis, attr, bf in scenarios:
        res = compute_lp_loss_deduction(inv, dist, inc, prev_d, dis, attr, bf)
        c = {
            'age': 40,
            'married': False,
            'children': [],
            'selfEmployment': inc,
            'extra': {
                'investments': inv,
                'distributions': dist,
                'income': inc,
                'prev_deductions': prev_d,
                'disallowed_amounts': dis,
                'attributed_deductions': attr,
                'non_allowable_bf': bf,
            },
        }
        pts.append(F.pt('limited_partner', c, inv, res, []))
    return F.number(pts)


run = F.runner(ID, points)
