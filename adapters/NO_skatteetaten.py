"""Norway: Inntektsskatt og trygdeavgift 2025 (Stortingets skattevedtak for 2025 & regjeringen.no Skattesatser 2025) — Route 3 official statutes.
Original calculator URL: https://www.skatteetaten.no/satser/maksimale-effektive-marginale-skattesatser/?year=2025
Official statutory sources:
  - FOR-2024-12-13-3203 (Stortingets skattevedtak 2025, lovdata.no, held in no/law/stv_skatt2025.txt):
    Trinnskatt § 3-1 (217,400 / 306,050 / 697,150 / 942,400 / 1,410,750 NOK at 1.7% / 4.0% / 13.7% / 16.7% / 17.7%),
    Fellesskatt § 3-2 (6.6%), Fylkes-/kommuneskatt § 3-8 (2.65% + 12.75% = 15.40%),
    Minstefradrag max § 6-1 (92,000 NOK), Personfradrag § 6-3 (108,550 NOK).
  - regjeringen.no Skattesatser 2025 (official page, copy of 2024-11-04): Trygdeavgift lønnsinntekt 7.7%, <17/>69 5.1%, nedre grense 99,650 NOK, opptrappingssats 25%.
  - Skatteloven § 6-32(1)a (46% minstefradrag) & Folketrygdloven § 23-3(4) (25% cap).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_skatteetaten'
META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Inntektsskatt og trygdeavgift (Stortingets skattevedtak 2025)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'points': True,
    'currency': 'NOK',
    'url': 'https://www.skatteetaten.no/satser/maksimale-effektive-marginale-skattesatser/?year=2025',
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
        'url': 'https://lovdata.no/dokument/STV/forskrift/2024-12-13-3203',
        'snapshot': '2024-12-13',
        'note': 'Lovdata FOR-2024-12-13-3203 (Stortingets skattevedtak 2025) and regjeringen.no Skattesatser 2025 (official page, copy of 2024-11-04), plus skatteloven § 6-32 and folketrygdloven § 23-3.',
    },
}
INPUTS = {'lønnsinntekt (wages, NOK)': 'wages', 'alder (age)': 'age'}

TRINN_2025 = [
    (217_400, 306_050, 0.017),
    (306_050, 697_150, 0.040),
    (697_150, 942_400, 0.137),
    (942_400, 1_410_750, 0.167),
    (1_410_750, None, 0.177),
]


def no_tax_2025(wages, age):
    minstefradrag = min(wages, min(92_000, math.floor(wages * 0.46)))
    alminnelig = max(0, wages - minstefradrag)
    taxable_alm = max(0, alminnelig - 108_550)
    kommune = math.floor(taxable_alm * 0.1275)
    fylke = math.floor(taxable_alm * 0.0265)
    fellesskatt = math.floor(taxable_alm * 0.0660)
    trinn = 0.0
    for lo, hi, r in TRINN_2025:
        if wages > lo:
            hi = wages if hi is None else hi
            trinn += (min(wages, hi) - lo) * r
    trinnskatt = math.floor(trinn)
    income_tax = kommune + fylke + fellesskatt + trinnskatt

    if wages <= 99_650:
        trygd = 0
    else:
        rate = 0.051 if (age < 17 or age > 69) else 0.077
        trygd = min(math.floor(wages * rate), math.floor((wages - 99_650) * 0.25))
    return {'1100': income_tax, '2100': trygd}


WAGES = [80_000, 99_650, 120_000, 217_400, 306_050, 500_000, 600_000, 697_150, 942_400, 1_200_000, 1_410_750, 2_000_000]


def points():
    out = []
    for fam, age in [('single', 40), ('senior70', 70)]:
        for w in WAGES:
            out.append(F.pt(fam, {'wages': w, 'age': age}, w, no_tax_2025(w, age), []))
    return F.number(out)


run = F.runner(ID + '_alt', points)
