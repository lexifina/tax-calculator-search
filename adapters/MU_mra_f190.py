"""Mauritius — MRA Car Benefit Valuation & PAYE/PIT (IY 2025/2026, eff. 1 Oct 2025)."""
from adapters import _fixed as F

ID = 'MU_mra_f190'
URL = 'https://www.mra.mu/download/PayrollTaxes.pdf'

META = {
    'id': ID,
    'country': 'MU',
    'tax': 'Individual income tax / PAYE with fringe car benefit',
    'tax_year': 2026,
    'model_year': 2026,
    'kind': 'pdf_table',
    'access': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'MUR',
    'url': URL,
    'headings': {
        '1100': 'Income tax / PAYE including car fringe benefit, MUR',
    },
    'families': [],
    'note': 'MRA PayrollTaxes.pdf (Notice 6 Oct 2025, IY 2025/26 Tables 1-2): 0%/10%/20% PIT & 1/13th PAYE with revised car benefit tiers.',
}


def _ben(cost, cc=0, electric=False):
    if cost <= 3_000_000:
        if electric:
            return 13_500
        if cc <= 1600:
            return 12_000
        if cc <= 2000:
            return 13_500
        return 15_000
    if cost <= 5_000_000:
        return 25_000
    if cost <= 8_000_000:
        return 35_000
    return 50_000


def _pit(x):
    return round(F.brackets(x, [(500_000, 0.0), (1_000_000, 0.10), (None, 0.20)]), 2)


def _paye(x):
    return round(F.brackets(x, [(38_462, 0.0), (76_924, 0.10), (None, 0.20)]), 2)


def points():
    pts = []
    annual_u3 = [
        (300_000, 1_500_000, 1500, False, 12, '<=1600cc below threshold'),
        (400_000, 2_000_000, 1600, False, 12, 'cc=1600 edge'),
        (600_000, 2_500_000, 1601, False, 12, 'cc=1601 edge'),
        (600_000, 2_500_000, 1800, False, 12, '1601-2000cc worked'),
        (700_000, 3_000_000, 2000, False, 12, 'cost=3M cc=2000 edge'),
        (800_000, 2_900_000, 2001, False, 12, 'cc=2001 >2000cc'),
        (650_000, 2_800_000, 0, True, 12, 'EV <=3M'),
        (500_000, 2_200_000, 1500, False, 6, '6 months car benefit'),
    ]
    for w, cost, cc, ev, mo, note in annual_u3:
        b = _ben(cost, cc, ev)
        tot = w + b * mo
        pts.append(F.pt(
            'annual_under_3m',
            {'kind': 'household', 'period': 'annual', 'wages': w, 'car_cost': cost, 'cc': cc, 'electric': ev, 'months': mo},
            tot,
            {'1100': _pit(tot)},
            edges=[500_000, 1_000_000],
            note=note,
        ))
    annual_o3 = [
        (500_000, 3_000_001, 1800, False, 12, 'cost=3M+1 tier 25k'),
        (1_200_000, 4_200_000, 2000, False, 12, '3M-5M worked'),
        (900_000, 5_000_000, 2500, False, 12, 'cost=5M edge'),
        (900_000, 5_000_001, 2500, False, 12, 'cost=5M+1 tier 35k'),
        (1_500_000, 8_000_000, 3000, False, 12, 'cost=8M edge'),
        (1_500_000, 8_000_001, 3000, False, 12, 'cost=8M+1 tier 50k'),
    ]
    for w, cost, cc, ev, mo, note in annual_o3:
        b = _ben(cost, cc, ev)
        tot = w + b * mo
        pts.append(F.pt(
            'annual_over_3m',
            {'kind': 'household', 'period': 'annual', 'wages': w, 'car_cost': cost, 'cc': cc, 'electric': ev, 'months': mo},
            tot,
            {'1100': _pit(tot)},
            edges=[500_000, 1_000_000],
            note=note,
        ))
    monthly_cases = [
        (20_000, 1_800_000, 1400, False, 'below monthly 38462'),
        (45_000, 2_400_000, 1600, False, '10% monthly band'),
        (70_000, 2_800_000, 0, True, 'EV monthly worked'),
        (90_000, 6_000_000, 2500, False, '20% monthly band >5M car'),
    ]
    for mw, cost, cc, ev, note in monthly_cases:
        b = _ben(cost, cc, ev)
        tot = mw + b
        pts.append(F.pt(
            'monthly_paye',
            {'kind': 'household', 'period': 'monthly', 'monthly_wages': mw, 'car_cost': cost, 'cc': cc, 'electric': ev},
            tot,
            {'1100': _paye(tot)},
            edges=[38_462, 76_924],
            note=note,
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
