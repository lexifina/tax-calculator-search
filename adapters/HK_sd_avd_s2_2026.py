"""Hong Kong IRD: Stamp Duty Computation (Landed Properties) - Property Transfer
Ad Valorem Stamp Duty (AVD) (Part 1 of Scale 1 and Scale 2) - residential property (2026/27, effective 26 Feb 2026).
Official calculator source: https://www.ird.gov.hk/eng/ese/sd_comp/sdpt_s2_2026.htm
Saved copy: raw/HK_sd_avd_s2_2026/page.htm
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HK_sd_avd_s2_2026'
META = {
    'id': ID,
    'country': 'CN-HK',
    'tax': 'Stamp Duty (AVD Scale 2, 2026/27)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'HKD',
    'url': 'https://www.ird.gov.hk/eng/ese/sd_comp/sdpt_s2_2026.htm',
    'headings': {'4400': 'Ad valorem stamp duty (Scale 2)'},
    'families': [{
        'name': 'residential',
        'income_key': 'price',
        'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-03-01'}
    }],
}

INPUTS = {
    'Property price or value (T1)': 'price',
    'instrument date (post 26 Feb 2026 Scale 2)': 'date (fixed 2026-03-01)',
}

PRICES = [
    1_000_000, 2_000_000, 3_000_000, 4_000_000,
    4_100_000, 4_200_000, 4_300_000, 4_323_780,
    4_400_000, 4_500_000,
    4_600_000, 4_700_000, 4_800_000, 4_935_480,
    5_000_000, 5_500_000, 6_000_000,
    6_200_000, 6_400_000, 6_600_000, 6_642_860,
    7_000_000, 8_000_000, 9_000_000,
    9_200_000, 9_500_000, 9_800_000, 10_080_000,
    12_000_000, 15_000_000, 18_000_000, 20_000_000,
    20_500_000, 21_000_000, 21_500_000, 21_739_120,
    30_000_000, 50_000_000, 100_000_000,
    102_000_000, 105_000_000, 109_574_470, 110_000_000,
    120_000_000, 150_000_000,
]

EDGES = [
    4_000_000, 4_323_780, 4_500_000, 4_935_480, 6_000_000,
    6_642_860, 9_000_000, 10_080_000, 20_000_000, 21_739_120,
    100_000_000, 109_574_470,
]


def duty(p):
    # Matches SD_RATE_MIN_AMT / SD_EXCEEDS_AMT / SD_RATE / SD_MIN_DUTY in sdpt_s2_2026.htm
    if p <= 4_000_000:
        d = 100
    elif p <= 4_323_780:
        d = 100 + 0.20 * (p - 4_000_000)
    elif p <= 4_500_000:
        d = 0.015 * p
    elif p <= 4_935_480:
        d = 67_500 + 0.10 * (p - 4_500_000)
    elif p <= 6_000_000:
        d = 0.0225 * p
    elif p <= 6_642_860:
        d = 135_000 + 0.10 * (p - 6_000_000)
    elif p <= 9_000_000:
        d = 0.03 * p
    elif p <= 10_080_000:
        d = 270_000 + 0.10 * (p - 9_000_000)
    elif p <= 20_000_000:
        d = 0.0375 * p
    elif p <= 21_739_120:
        d = 750_000 + 0.10 * (p - 20_000_000)
    elif p <= 100_000_000:
        d = 0.0425 * p
    elif p <= 109_574_470:
        d = 4_250_000 + 0.30 * (p - 100_000_000)
    else:
        d = 0.065 * p
    return math.ceil(d)


def points():
    out = []
    for p in PRICES:
        case = {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2026-03-01', 'price': p}
        out.append(F.pt('residential', case, p, {'4400': duty(p)}, EDGES))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
