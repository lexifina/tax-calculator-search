"""Norway: Inntektsskatt og trygdeavgift 2026 (Stortingets skattevedtak for 2026 & Folketrygdavgiftsvedtak 2026) — Route 3 official statutes.
Original calculator URL: https://www.skatteetaten.no/person/skatt/skattekalkulator/
Official statutory sources (lovdata.no, cached in raw/NO_skatteetatberegnska_alt/):
  - FOR-2025-12-18-2747 (Stortingets skattevedtak 2026): Trinnskatt §§ 3-1, Fellesskatt § 3-2 (8.25%), Fylkes-/kommuneskatt § 3-8 (13.75%), Minstefradrag max § 6-1 (95,700 NOK), Personfradrag § 6-3 (114,540 NOK).
  - FOR-2025-12-18-2748 (Folketrygdvedtak 2026): Trygdeavgift § 6 (5.1% for <17 or >69), § 7 (7.6% wages).
  - Skatteloven § 6-32(1)a (46% minstefradrag) & Folketrygdloven § 23-3(4) (99,650 NOK nedre grense, 25% cap).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_skatteetatskattekalk'
META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Inntektsskatt og trygdeavgift (Stortingets skattevedtak og folketrygdvedtak 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'NOK',
    'url': 'https://www.skatteetaten.no/person/skatt/skattekalkulator/',
    'headings': {
        '1100': 'Inntektsskatt (kommune, fylke, fellesskatt, trinnskatt), NOK',
        '2100': 'Trygdeavgift av lønnsinntekt, NOK',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'senior70', 'income_key': 'wages', 'case': {'age': 70}},
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747',
        'snapshot': '2025-12-18',
        'note': 'Lovdata FOR-2025-12-18-2747 (Stortingets skattevedtak 2026) and FOR-2025-12-18-2748 (folketrygdavgifter 2026), plus skatteloven § 6-32 and folketrygdloven § 23-3.',
    },
}
INPUTS = {'lønnsinntekt (wages, NOK)': 'wages', 'alder (age)': 'age'}

TRINN_2026 = [
    (226_100, 318_300, 0.017),
    (318_300, 725_050, 0.040),
    (725_050, 980_100, 0.137),
    (980_100, 1_467_200, 0.168),
    (1_467_200, None, 0.178),
]


def no_tax_2026(wages, age):
    minstefradrag = min(wages, min(95_700, math.floor(wages * 0.46)))
    alminnelig = max(0, wages - minstefradrag)
    taxable_alm = max(0, alminnelig - 114_540)
    kommune = math.floor(taxable_alm * 0.1135)
    fylke = math.floor(taxable_alm * 0.0240)
    fellesskatt = math.floor(taxable_alm * 0.0825)
    trinn = 0.0
    for lo, hi, r in TRINN_2026:
        if wages > lo:
            hi = wages if hi is None else hi
            trinn += (min(wages, hi) - lo) * r
    trinnskatt = math.floor(trinn)
    income_tax = kommune + fylke + fellesskatt + trinnskatt

    if wages <= 99_650:
        trygd = 0
    else:
        rate = 0.051 if (age < 17 or age > 69) else 0.076
        trygd = min(math.floor(wages * rate), math.floor((wages - 99_650) * 0.25))
    return {'1100': income_tax, '2100': trygd}


WAGES = [80_000, 99_650, 120_000, 226_100, 318_300, 500_000, 600_000, 725_050, 980_100, 1_200_000, 1_467_200, 2_000_000]


def points():
    out = []
    for fam, age in [('single', 40), ('senior70', 70)]:
        for w in WAGES:
            out.append(F.pt(fam, {'wages': w, 'age': age}, w, no_tax_2026(w, age), []))
    return F.number(out)


run = F.runner(ID + '_alt', points)
