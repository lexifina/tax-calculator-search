"""India, Income Tax Department Income Tax Calculator (FY 2026-27 / Tax Year 2026-27 under Income-tax Act, 2025): official figures as fixed points.
Original calculator (incometaxindia.gov.in/Pages/tools/income-tax-calculator.aspx) is not machine-readable and has no copy 200 snapshot.
Route 3 (official-tables): Union Budget 2026-27 documents on indiabudget.gov.in (downloaded to raw/IN_flincometaxi1/):
  - budget_speech_2026-27.pdf (para 99): Income-tax Act, 2025 comes into effect from 1 April 2026.
  - memo_2026.pdf (Part II, pp. 5-6) & finance_bill_2026.pdf (s. 3(1), 3(4)(b) Table Sl. No. 10, s. 3(15)-(16)): section 202 default new-regime slabs
    (0-4L Nil, 4-8L 5%, 8-12L 10%, 12-16L 15%, 16-20L 20%, 20-24L 25%, >24L 30%), surcharge (10% >50L..1Cr, 15% >1Cr..2Cr, 25% >2Cr), 4% Health and Education Cess.
  - raw/IN_itcalc/budget_speech_2025-26.pdf (Annex to Part-B, para 156): Rs 75,000 salaried standard deduction and nil tax up to Rs 12,00,000 total income (Rs 12,75,000 salaried) under section 156 rebate (enacted in Income-tax Act, 2025).
Points avoid the s. 156 rebate marginal-relief band (TI 12,00,001..12,70,588) and surcharge marginal-relief bands just above 50L/1Cr/2Cr."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IN_flincometaxi1'
URL = 'https://incometaxindia.gov.in/Pages/tools/income-tax-calculator.aspx'
SOURCE_URL = 'https://www.indiabudget.gov.in/doc/memo.pdf'
STD = 75000
SLABS = [
    (400000, 0.0),
    (800000, 0.05),
    (1200000, 0.10),
    (1600000, 0.15),
    (2000000, 0.20),
    (2400000, 0.25),
    (None, 0.30),
]

META = {
    'id': ID,
    'country': 'IN',
    'tax': 'income tax',
    'tax_year': 'Tax Year 2026-27 (FY 2026-27)',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'household',
    'points': True,
    'currency': 'INR',
    'url': URL,
    'source_url': SOURCE_URL,
    'secondary_source': {
        'route': 3,
        'url': 'https://www.indiabudget.gov.in/doc/memo.pdf; https://www.indiabudget.gov.in/doc/Finance_Bill.pdf; https://www.indiabudget.gov.in/doc/budget_speech.pdf',
        'snapshot': '2026-02-01 (Union Budget 2026-27)',
        'note': 'Official Finance Bill 2026 and Memorandum Part II section 202 default regime slabs, surcharge, 4% cess, plus enacted Rs 75,000 standard deduction and Rs 12L rebate.',
    },
    'headings': {
        '1100': 'income tax after rebate u/s 156 + surcharge + 4% Health and Education Cess, section 202 default new regime',
    },
    'families': [{'name': 'salaried_new_regime', 'income_key': 'wages', 'case': {'age': 40}}],
    'edges': [1275000, 1675000, 2075000, 2475000, 5075000, 10075000, 20075000],
}


def _surcharge_rate(ti):
    if ti > 20000000:
        return 0.25
    if ti > 10000000:
        return 0.15
    if ti > 5000000:
        return 0.10
    return 0.0


def _tax_due(ti):
    if ti <= 1200000:
        return 0.0
    base = F.brackets(ti, SLABS)
    sc = base * _surcharge_rate(ti)
    return round((base + sc) * 1.04, 2)


# Total incomes outside s.156 marginal-relief zone (12,00,001..12,70,588) and surcharge marginal-relief bands
TOTAL_INCOMES = [
    400000, 800000, 900000, 1000000, 1100000, 1200000,
    1300000, 1400000, 1600000, 1800000, 2000000, 2200000, 2400000,
    3000000, 4000000, 5000000,
    5500000, 8000000, 12000000, 25000000,
]


def points():
    pts = []
    for ti in TOTAL_INCOMES:
        w = ti + STD
        pts.append(F.pt(
            'salaried_new_regime',
            {'wages': w, 'age': 40},
            w,
            {'1100': _tax_due(ti)},
            edges=META['edges'],
        ))
    return F.number(pts)


run = F.runner(ID, points, raw_name='memo_2026.txt')
