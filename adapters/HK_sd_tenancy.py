"""Hong Kong IRD: Stamp Duty Computation (Landed Properties) - Tenancy Agreement
Official calculator source: https://www.ird.gov.hk/eng/ese/sd_comp/sdta.htm
Saved copy: raw/HK_sd_tenancy/source.txt
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HK_sd_tenancy'
META = {
    'id': ID,
    'country': 'CN-HK',
    'tax': 'Stamp Duty (Tenancy Agreement)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'js-app',
    'case_kind': 'document',
    'points': True,
    'currency': 'HKD',
    'url': 'https://www.ird.gov.hk/eng/ese/sd_comp/sdta.htm',
    'headings': {'4400': 'Stamp duty on tenancy agreement'},
    'families': [
        {'name': 'term_le_1yr', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'lease', 'termMonths': 12}},
        {'name': 'term_1_to_3yr', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'lease', 'termMonths': 24}},
        {'name': 'term_gt_3yr', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'lease', 'termMonths': 48}},
        {'name': 'term_uncertain', 'income_key': 'amount', 'case': {'kind': 'document', 'document': 'lease', 'termMonths': 0}},
    ],
}

INPUTS = {
    'Term of tenancy (R1)': 'termMonths (<=12, 13-36, >36, uncertain)',
    'Total / yearly average rent (T4 / T1)': 'amount',
}

AMOUNTS = [12_000, 60_000, 120_000, 120_050, 240_000, 240_050, 360_000, 600_000, 1_200_000, 2_400_000]


def duty(amount, rate_pct):
    rounded_base = math.ceil(amount / 100.0) * 100
    return math.ceil(rounded_base * rate_pct / 100.0)


def points():
    pts = []
    specs = [
        ('term_le_1yr', 12, 0.25),
        ('term_1_to_3yr', 24, 0.50),
        ('term_gt_3yr', 48, 1.00),
        ('term_uncertain', 0, 0.25),
    ]
    for fam, months, rate in specs:
        for amt in AMOUNTS:
            case = {'kind': 'document', 'document': 'lease', 'termMonths': months, 'amount': amt}
            pts.append(F.pt(fam, case, amt, {'4400': duty(amt, rate)}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
