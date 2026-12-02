"""Switzerland: AHV/IV/EO contributions for non-employed persons (Merkblatt 2.03, Stand 1.1.2026).
Original URL:
  https://www.ahv-iv.ch/fr/Assurances-sociales/Assurance-vieillesse-et-survivants-AVS/Modules-de-calcul/Calcul-des-cotisations-pour-des-personnes-sans-activit%C3%A9-lucrative
Official alternative URL:
  https://ahv-iv.ch/p/2.03.d (AHV/IV Merkblatt 2.03 Beiträge der Nichterwerbstätigen, Stand 1. Januar 2026)
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/CH_ahvivcalculdes3_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_ahvivcalculdes3'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'AHV/IV/EO Nichterwerbstätige (Non-employed social security, Merkblatt 2.03 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://ahv-iv.ch/p/2.03.d',
    'headings': {'2100': 'AHV/IV/EO Nichterwerbstätige'},
    'families': [
        {
            'name': 'non_employed_pension',
            'income_key': 'pension',
            'case': {'age': 45, 'married': False, 'children': []},
        },
    ],
    'law_urls': ['https://ahv-iv.ch/p/2.03.d'],
}
INPUTS = {'annual pension income (CHF, multiplied by 20 per Merkblatt 2.03)': 'pension'}


def non_employed_ahv_2026(pension):
    """Merkblatt 2.03 (Stand 1. Januar 2026), Beitragstabelle für Nichterwerbstätige:
    Base = Vermögen + 20 * Renteneinkommen.
    < 350,000 -> 530 CHF;
    350,000 .. 1,750,000 -> 636 + 106 * floor((base - 350,000) / 50,000);
    1,750,000 .. 8,950,000 -> 3,604 + 159 * floor((base - 1,750,000) / 50,000);
    >= 8,950,000 -> max 26,500 CHF.
    """
    base = 20.0 * float(pension)
    if base < 350_000:
        return 530.0
    if base >= 8_950_000:
        return 26_500.0
    step = int((base - 350_000) // 50_000)
    if base < 1_750_000:
        return float(636 + 106 * step)
    step_hi = int((base - 1_750_000) // 50_000)
    return float(3_604 + 159 * step_hi)


PENSIONS = [
    5_000, 10_000, 17_500, 20_000, 25_000, 30_000, 40_000, 50_000,
    60_000, 75_000, 87_500, 90_000, 100_000, 150_000, 200_000,
    300_000, 400_000, 447_500, 500_000,
]


def points():
    out = []
    for p in PENSIONS:
        out.append(F.pt(
            'non_employed_pension',
            {'age': 45, 'married': False, 'children': [], 'pension': p},
            p,
            {'2100': non_employed_ahv_2026(p)},
            [17_500, 87_500, 447_500],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
