"""Australia: ATO Tax withheld calculator (PAYG withholding) — Schedule 1, Scale 2.
Route 3:
- Taxation Administration (Withholding Schedules) Instrument 2026 (F2026L00716), made 12 June 2026,
  effective 1 July 2026 for the 2026-27 income year (held: raw/AU_flatogovau2/F2026L00716.html).
  Schedule 1 explicitly states: "our website ato.gov.au provides the following tools which are based on
  the formulas in this schedule: tax withheld calculator".
- Scale 2 (resident, TFN provided, tax-free threshold claimed; includes 2% Medicare levy & phase-in,
  excludes LITO which is an annual assessment offset):
  - Weekly (52/yr): x = floor(wages / 52) + 0.99; y = round_half_up(max(0, a*x - b)); annual = 52 * y.
  - Fortnightly (26/yr): fn = wages / 26; x = floor(fn / 2) + 0.99; y = round_half_up(max(0, a*x - b));
    annual = 26 * (2 * y).
  - Monthly (12/yr): m = wages / 12; if round(m*100)%100 == 33: m += 0.01;
    x = floor(m * 3 / 13) + 0.99; y = round_half_up(max(0, a*x - b));
    monthly = round_half_up(y * 13 / 3); annual = 12 * monthly.
  - Quarterly (4/yr): q = wages / 4; x = floor(q / 13) + 0.99; y = round_half_up(max(0, a*x - b));
    annual = 4 * (13 * y).
- Points are taken where LITO is nil (wages <= 18,200 or >= 66,700), matching AU_simple's scope
  against KEPT model heads '1100:incomeTax,medicareLevy'. Note: AU KEPT 2026 model still uses the
  2025-26 16% bracket ($18,201-$45,000), whereas F2026L00716 (2026-27) uses 15% (-$268/yr max).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_twc'
ORIG_URL = 'https://www.ato.gov.au/calculators-and-tools/tax-withheld-calculator'
SOURCE_URL = 'https://www.legislation.gov.au/F2026L00716/asmade/2026-06-12/text/original/epub/OEBPS/document_1/document_1.html'
RAW_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'raw', 'AU_flatogovau2', 'F2026L00716.html',
)

# Schedule 1, Scale 2 (resident, tax-free threshold claimed): (x_less_than, a, b)
SCALE2_2026_27 = [
    (362, 0.0, 0.0),
    (538, 0.1500, 54.3462),
    (673, 0.2500, 108.2135),
    (721, 0.1700, 54.3473),
    (865, 0.1790, 60.8377),
    (1282, 0.3227, 185.1935),
    (2596, 0.3200, 181.7319),
    (3653, 0.3900, 363.4627),
    (float('inf'), 0.4700, 655.7704),
]

EDGES = [18200, 45000, 66667, 135000, 190000]
AMOUNTS = [
    5000, 18200, 66700, 80000, 100000,
    134900, 135100, 175000, 189900, 190100, 250000, 400000,
]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'ATO Tax withheld calculator (PAYG withholding — Scale 2)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'official-tables',
    'case_kind': 'household',
    'points': True,
    'currency': 'AUD',
    'url': ORIG_URL,
    'headings': {
        '1100:incomeTax,medicareLevy': 'Annualized Scale 2 PAYG withholding (income tax + 2% Medicare levy, AUD)',
    },
    'families': [
        {'name': 'weekly_scale2', 'income_key': 'wages', 'case': {'age': 40, 'period': 'weekly'}},
        {'name': 'fortnightly_scale2', 'income_key': 'wages', 'case': {'age': 40, 'period': 'fortnightly'}},
        {'name': 'monthly_scale2', 'income_key': 'wages', 'case': {'age': 40, 'period': 'monthly'}},
        {'name': 'quarterly_scale2', 'income_key': 'wages', 'case': {'age': 40, 'period': 'quarterly'}},
    ],
    'edges': EDGES,
    'ready': True,
    'secondary_source': {
        'route': 3,
        'url': SOURCE_URL,
        'snapshot': 'F2026L00716-2026-06-12',
        'note': 'Federal Register of Legislation F2026L00716 (Taxation Administration (Withholding Schedules) Instrument 2026, 2026-27 income year, Schedule 1 Scale 2 weekly/fortnightly/monthly/quarterly formulas).',
    },
}

INPUTS = {
    'period': 'weekly | fortnightly | monthly | quarterly',
    'tfn_threshold': 'claimed (Scale 2)',
    'residency': 'resident full year',
}


def _round_half_up(val):
    return int(math.floor(val + 0.5 + 1e-12))


def _weekly_withhold(x):
    for lim, a, b in SCALE2_2026_27:
        if x < lim:
            y = max(0.0, a * x - b)
            return _round_half_up(y)
    return 0


def payg_annual(annual_wages, period='weekly'):
    w = max(0.0, float(annual_wages))
    if period == 'fortnightly':
        fn = w / 26.0
        x = math.floor(fn / 2.0 + 1e-12) + 0.99
        weekly_y = _weekly_withhold(x)
        return float(26 * (2 * weekly_y))
    if period == 'monthly':
        m = w / 12.0
        cents = int(round(m * 100)) % 100
        if cents == 33:
            m += 0.01
        x = math.floor(m * 3.0 / 13.0 + 1e-12) + 0.99
        weekly_y = _weekly_withhold(x)
        monthly_y = _round_half_up(weekly_y * 13.0 / 3.0)
        return float(12 * monthly_y)
    if period == 'quarterly':
        q = w / 4.0
        x = math.floor(q / 13.0 + 1e-12) + 0.99
        weekly_y = _weekly_withhold(x)
        return float(4 * (13 * weekly_y))
    # weekly default
    x = math.floor(w / 52.0 + 1e-12) + 0.99
    weekly_y = _weekly_withhold(x)
    return float(52 * weekly_y)


def points():
    pts = []
    for period, fam in [
        ('weekly', 'weekly_scale2'),
        ('fortnightly', 'fortnightly_scale2'),
        ('monthly', 'monthly_scale2'),
        ('quarterly', 'quarterly_scale2'),
    ]:
        for amt in AMOUNTS:
            pts.append({
                'family': fam,
                'case': {'wages': amt, 'age': 40, 'period': period},
                'amount': amt,
                'edges': EDGES,
                'outputs': {'1100:incomeTax,medicareLevy': payg_annual(amt, period)},
            })
    return F.number(pts)


def run(case):
    w = case.get('wages', 0)
    period = case.get('period', 'weekly')
    return {'outputs': {'1100:incomeTax,medicareLevy': payg_annual(w, period)}, 'raw_file': RAW_FILE}


def eval(case):
    return run(case)['outputs']


def snap(x):
    return int(round(x))
