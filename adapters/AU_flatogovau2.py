"""Australia: ATO PAYG withholding Schedule 1 (Statement of formulas for calculating amounts to be withheld).
Route 3:
- Taxation Administration (Withholding Schedules) Instrument 2026 (F2026L00716), made 12 June 2026,
  effective 1 July 2026 for the 2026-27 income year (held: raw/AU_flatogovau2/F2026L00716.html).
- Scale 2 (payee claimed the tax-free threshold in TFN declaration, resident, includes 2% Medicare levy
  and Medicare levy phase-in; does NOT include LITO, which is an annual assessment offset):
  weekly earnings x = floor(annual_wages / 52) + 0.99;
  weekly withholding y = round_half_up(max(0, a * x - b)); annualized = 52 * y.
- Points are taken where LITO is nil (wages <= 18,200 or >= 66,700), matching AU_simple's scope
  against KEPT model heads '1100:incomeTax,medicareLevy'. Note: AU KEPT 2026 model still uses the
  2025-26 16% bracket ($18,201-$45,000), whereas F2026L00716 (2026-27) uses 15% (-$268/yr max).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_flatogovau2'
ORIG_URL = 'https://www.ato.gov.au/rates-and-codes/tax-tables'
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
    5000, 12000, 18200, 66700, 70000, 80000, 90000, 100000,
    120000, 134900, 135100, 150000, 175000, 189900, 190100, 250000, 400000,
]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'PAYG withholding (Scale 2 resident with tax-free threshold)',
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
        {'name': 'resident_tft', 'income_key': 'wages', 'case': {'age': 40}},
    ],
    'edges': EDGES,
    'ready': True,
    'secondary_source': {
        'route': 3,
        'url': SOURCE_URL,
        'snapshot': 'F2026L00716-2026-06-12',
        'note': 'Federal Register of Legislation F2026L00716 (Taxation Administration (Withholding Schedules) Instrument 2026, 2026-27 income year, Scale 2).',
    },
}

INPUTS = {
    'weekly_earnings': 'floor(wages / 52) + 0.99 (AUD)',
    'tfn_threshold': 'claimed (Scale 2)',
    'residency': 'resident full year',
}


def payg_annual(annual_wages):
    w = max(0.0, float(annual_wages))
    x = math.floor(w / 52.0) + 0.99
    for lim, a, b in SCALE2_2026_27:
        if x < lim:
            y = max(0.0, a * x - b)
            weekly = int(y + 0.5)  # half-dollar rounds up per Schedule 1 rounding rule
            return float(52 * weekly)
    return 0.0


def points():
    pts = []
    for amt in AMOUNTS:
        pts.append({
            'family': 'resident_tft',
            'case': {'wages': amt, 'age': 40},
            'amount': amt,
            'edges': EDGES,
            'outputs': {'1100:incomeTax,medicareLevy': payg_annual(amt)},
        })
    return F.number(pts)


def run(case):
    w = case.get('wages', 0)
    return {'outputs': {'1100:incomeTax,medicareLevy': payg_annual(w)}, 'raw_file': RAW_FILE}


def eval(case):
    return run(case)['outputs']


def snap(x):
    return int(round(x))
