"""Switzerland: AHV/IV/EO contributions for self-employed persons (Merkblatt 2.02, Stand 1.1.2026).
Original URL (timeout): https://www.ahv-iv.ch/fr/Assurances-sociales/Assurance-vieillesse-et-survivants-AVS/Modules-de-calcul/Calcul-des-cotisations-des-ind%C3%A9pendants
Official alternative URL: https://ahv-iv.ch/p/2.02.d (AHV/IV Merkblatt 2.02 Beiträge der Selbstständigerwerbenden, Stand 1.1.2026)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/CH_ahvivcalculdes2/ and raw/CH_ahvivcalculdes2_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_ahvivcalculdes2'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'AHV/IV/EO Selbstständigerwerbende (Self-employed social security, Merkblatt 2.02 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://ahv-iv.ch/p/2.02.d',
    'headings': {'2300': 'AHV/IV/EO Selbstständigerwerbende'},
    'families': [
        {
            'name': 'self_employed_ahv',
            'income_key': 'selfEmployment',
            'case': {'age': 40},
        },
    ],
    'law_urls': ['https://ahv-iv.ch/p/2.02.d'],
}
INPUTS = {'net self-employment income (CHF)': 'selfEmployment'}

# Merkblatt 2.02 (Stand 1. Januar 2026), Sinkende Beitragsskala:
# < 10 100 -> Mindestbeitrag CHF 530; >= 60 500 -> 10.000%
SCALE_2026 = [
    (10_100, 17_600, 0.05371),
    (17_600, 23_000, 0.05494),
    (23_000, 25_500, 0.05617),
    (25_500, 28_000, 0.05741),
    (28_000, 30_500, 0.05864),
    (30_500, 33_000, 0.05987),
    (33_000, 35_500, 0.06235),
    (35_500, 38_000, 0.06481),
    (38_000, 40_500, 0.06728),
    (40_500, 43_000, 0.06976),
    (43_000, 45_500, 0.07222),
    (45_500, 48_000, 0.07469),
    (48_000, 50_000, 0.07840),
    (50_000, 53_000, 0.08209),
    (53_000, 55_500, 0.08580),
    (55_500, 58_000, 0.08951),
    (58_000, 60_500, 0.09321),
]


def ahv_se_2026(inc):
    if inc < 10_100:
        return 530.0
    for lo, hi, rate in SCALE_2026:
        if lo <= inc < hi:
            return round(inc * rate, 2)
    return round(inc * 0.10000, 2)


INCOMES = [5_000, 10_000, 15_000, 20_000, 24_000, 29_000, 34_000, 39_000, 44_000, 49_000, 51_000, 56_000, 59_000, 60_500, 80_000, 100_000, 150_000]


def points():
    out = []
    for x in INCOMES:
        edges = [10_100, 17_600, 23_000, 25_500, 28_000, 30_500, 33_000, 35_500, 38_000, 40_500, 43_000, 45_500, 48_000, 50_000, 53_000, 55_500, 58_000, 60_500]
        out.append(F.pt('self_employed_ahv', {'selfEmployment': x, 'age': 40}, x, {'2300': ahv_se_2026(x)}, edges))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
