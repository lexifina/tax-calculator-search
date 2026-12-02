"""Ireland: Income tax and credits/reliefs (2026) — Route 3 official tables from Revenue.ie.

Replaces the missing Revenue.ie tax relief calculator URL
`https://www.revenue.ie/en/personal-tax-credits-reliefs-and-exemptions/tax-relief-calculator/index.aspx`
(HTTP 404) with Revenue.ie's official 2026 tax rates, bands and credits table
(`revenue_tax_relief_charts.html`, published 01 January 2026) and calculation guide
(`how_it_calc.html`, excluding USC).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IE_flrevenueie2'

META = {
    'id': ID,
    'country': 'IE',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'Income tax',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [{'name': 'single'}, {'name': 'single_parent'}, {'name': 'married_one'}, {'name': 'married_two'}],
    'headings': {
        '1100:incomeTax': 'Irish Income Tax (2026 standard/higher bands less personal, PAYE & SPCCC credits; excludes USC)',
    },
    'source_url': 'https://www.revenue.ie/en/personal-tax-credits-reliefs-and-exemptions/tax-relief-charts/index.aspx',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.revenue.ie/en/personal-tax-credits-reliefs-and-exemptions/tax-relief-charts/index.aspx',
        'snapshot': '2026-01-01',
        'note': (
            'Revenue.ie official 2026 tax rates, bands and credits (published 01 Jan 2026), '
            'plus Revenue.ie "How Income Tax is calculated" (how_it_calc.html, excludes USC). '
            'Original Revenue.ie tax-relief-calculator URL returned HTTP 404.'
        ),
    },
    'notes': (
        '2026 bands: Single/widowed no children EUR 44,000 @ 20%; Single Person Child Carer '
        'EUR 48,000 @ 20%; Married one earner EUR 53,000 @ 20%; Married two earners EUR 53,000 + '
        'min(EUR 35,000, lower_income) @ 20%; balance @ 40%. Credits: Single EUR 2,000; Married EUR 4,000; '
        'Employee PAYE EUR 2,000 per earner (capped at 20% of own PAYE wages); SPCCC EUR 1,900.'
    ),
}

INPUTS = {'kind': 'household'}


def _income_tax(wages, married=False, spouse_wages=0, has_child=False):
    total = wages + (spouse_wages if married else 0)
    if married:
        if spouse_wages > 0:
            lower = min(wages, spouse_wages)
            band = 53000 + min(35000, lower)
        else:
            band = 53000
        personal_credit = 4000
        paye_credit = min(2000, round(0.20 * wages)) + (min(2000, round(0.20 * spouse_wages)) if spouse_wages > 0 else 0)
        spccc = 0
    else:
        band = 48000 if has_child else 44000
        personal_credit = 2000
        paye_credit = min(2000, round(0.20 * wages))
        spccc = 1900 if has_child else 0

    std_part = min(total, band)
    high_part = max(0, total - band)
    gross_tax = 0.20 * std_part + 0.40 * high_part
    credits = personal_credit + paye_credit + spccc
    return round(max(0.0, gross_tax - credits))


_CASES = [
    ('single', 15000, False, 0, []),
    ('single', 20000, False, 0, []),
    ('single', 30000, False, 0, []),
    ('single', 44000, False, 0, []),
    ('single', 50000, False, 0, []),
    ('single', 75000, False, 0, []),
    ('single', 120000, False, 0, []),
    ('single_parent', 30000, False, 0, [5]),
    ('single_parent', 48000, False, 0, [5]),
    ('single_parent', 60000, False, 0, [5]),
    ('married_one', 30000, True, 0, []),
    ('married_one', 53000, True, 0, []),
    ('married_one', 70000, True, 0, []),
    ('married_one', 100000, True, 0, []),
    ('married_two', 40000, True, 20000, []),
    ('married_two', 50000, True, 40000, []),
    ('married_two', 70000, True, 40000, []),
    ('married_two', 100000, True, 50000, []),
]


def points():
    pts = []
    for fam, w, mar, sw, kids in _CASES:
        case = {'wages': w, 'married': mar}
        if mar:
            case['spouse'] = {'wages': sw}
        if kids:
            case['children'] = kids
        tax = _income_tax(w, married=mar, spouse_wages=sw, has_child=bool(kids))
        pts.append(
            F.pt(
                fam,
                case,
                w + sw,
                {'1100:incomeTax': tax},
                note=f'wages={w}, married={mar}, spouse={sw}, kids={len(kids)}',
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='revenue_tax_relief_charts.html')
