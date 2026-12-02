"""Norway: Inntektsskatt og trygdeavgift 2026 (Stortingets skattevedtak for 2026 & Folketrygdavgiftsvedtak 2026).
Original URL: https://www.skatteetaten.no/beregning-skatt/
Official alternative URLs (lovdata.no):
  - Stortingets skattevedtak for inntektsåret 2026 (FOR-2025-12-18-2747):
    https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747
    § 3-1 Trinnskatt: >226,100 (1.7%), >318,300 (4.0%), >725,050 (13.7%), >980,100 (16.8%), >1,467,200 (17.8%)
    § 3-2 Fellesskatt: 8.25% (alminnelig inntekt outside Finnmark/Nord-Troms)
    § 3-8 Fylkes- og kommuneskatt: max 2.40% + 11.35% = 13.75% (total alminnelig inntekt 22.00%)
    § 6-1 Minstefradrag i lønnsinntekt max: 95,700 NOK (46% per skatteloven § 6-32(1)a)
    § 6-3 Personfradrag klasse 1: 114,540 NOK
  - Stortingets vedtak om avgifter til folketrygden 2026 (FOR-2025-12-18-2748):
    https://lovdata.no/dokument/STV/forskrift/2025-12-18-2748
    § 6: 5.1% for persons >69 years (and <17 or pension)
    § 7: 7.6% for wages (lønnsinntekt)
  - Skatteloven § 6-32(1)a: https://lovdata.no/dokument/NL/lov/1999-03-26-14/%C2%A76-32
  - Folketrygdloven § 23-3(4): https://lovdata.no/lov/1997-02-28-19/%C2%A723-3
    Nedre grense 99,650 NOK; 25% cap above 99,650 NOK.
Fixed-point adapter (b01, 2026-11-30). Sources saved in raw/NO_skatteetatberegnska_alt/.
"""
import math
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_skatteetatberegnska'
META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Inntektsskatt og trygdeavgift (Stortingets skattevedtak og folketrygdvedtak 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'NOK',
    'url': 'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747',
    'headings': {
        '1100': 'Inntektsskatt (kommune, fylke, fellesskatt, trinnskatt), NOK',
        '2100': 'Trygdeavgift av lønnsinntekt, NOK',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40}},
        {'name': 'senior70', 'income_key': 'wages', 'case': {'age': 70}},
    ],
    'law_urls': [
        'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747',
        'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2748',
        'https://lovdata.no/dokument/NL/lov/1999-03-26-14/%C2%A76-32',
        'https://lovdata.no/lov/1997-02-28-19/%C2%A723-3',
    ],
}
INPUTS = {'lønnsinntekt (wages, NOK)': 'wages', 'alder (age)': 'age'}

TRINN_2026 = [
    (226_100, 318_300, 0.017),
    (318_300, 725_050, 0.040),
    (725_050, 980_100, 0.137),
    (980_100, 1_467_200, 0.168),
    (1_467_200, float('inf'), 0.178),
]


def no_tax_2026(wages, age):
    minstefradrag = min(round(wages * 0.46), 95_700)
    grunnlag = max(0, wages - minstefradrag - 114_540)
    kommune = math.floor(grunnlag * 0.1135)
    fylke = math.floor(grunnlag * 0.0240)
    fellesskatt = math.floor(grunnlag * 0.0825)
    trinn = 0.0
    for lo, hi, r in TRINN_2026:
        if wages > lo:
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


def snap(x):
    return int(round(x))
