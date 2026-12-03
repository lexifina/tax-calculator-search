"""Norway: Formuesskatt på næringseiendom 2026 (Skatteloven § 4-10(7) & Stortingets skattevedtak for 2026 §§ 2-1, 2-3).
Original URL:
  https://www.skatteetaten.no/bedrift-og-organisasjon/rapportering-og-bransjer/bransjer-med-egne-regler/eiendom-og-bolig/naringseiendomkalkulator/
Official alternative URLs (lovdata.no):
  - Skatteloven § 4-10(7) (LOV-1999-03-26-14):
    https://lovdata.no/dokument/NL/lov/1999-03-26-14/KAPITTEL_4-2
    "Verdien av næringseiendom settes til 80 prosent av eiendommens beregnede utleieverdi. ...
     Hvis skattyter krever det, skal verdien settes ned til 80 prosent av eiendommens dokumenterte omsetningsverdi."
  - Stortingets skattevedtak for inntektsåret 2026 (FOR-2025-12-18-2747) §§ 2-1, 2-3:
    https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747
    § 2-1 (state wealth tax): single threshold 1,900,000 NOK (0.65% up to 21,500,000; 0.75% above);
    married joint threshold 3,800,000 NOK (0.65% up to 43,000,000; 0.75% above).
    § 2-3 (municipal wealth tax): threshold 1,900,000 NOK (married 3,800,000 NOK), default max rate 0.35%.
    Combined: 1.00% on first band, 1.10% above upper threshold.
Fixed-point adapter (b109, 2026-12-03). Sources saved in raw/NO_skatteetatnaringseie/ & raw/NO_skatteetatberegnska_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NO_skatteetatnaringseie'
META = {
    'id': ID,
    'country': 'NO',
    'tax': 'Formuesskatt på næringseiendom (Skatteloven § 4-10(7) 80% formuesverdi & Stortingets skattevedtak 2026 §§ 2-1, 2-3)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'NOK',
    'url': 'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747',
    'headings': {
        '4200': 'Formuesskatt til stat og kommune (1.00% / 1.10%), NOK',
    },
    'families': [
        {'name': 'single_commercial', 'income_key': 'market_value', 'case': {'wages': 0, 'age': 45, 'married': False}},
        {'name': 'married_commercial', 'income_key': 'market_value', 'case': {'wages': 0, 'age': 45, 'married': True}},
    ],
    'law_urls': [
        'https://lovdata.no/dokument/NL/lov/1999-03-26-14/KAPITTEL_4-2',
        'https://lovdata.no/dokument/STV/forskrift/2025-12-18-2747',
    ],
}
INPUTS = {
    'omsetningsverdi / utleieverdi næringseiendom (NOK)': 'market_value',
    'formuesverdi (80%, Skatteloven § 4-10(7))': 'ext.assets[0].value',
    'ektefelle (married)': 'married',
}


def wealth_tax_2026(market_val: int, married: bool) -> float:
    # Skatteloven § 4-10(7): formuesverdi = 80% of calculated rental value / documented market value
    assessed = int(round(market_val * 0.80))
    bunn = 3_800_000 if married else 1_900_000
    trinn2 = 43_000_000 if married else 21_500_000
    if assessed <= bunn:
        return 0.0
    muni = (assessed - bunn) * 0.0035
    if assessed <= trinn2:
        state = (assessed - bunn) * 0.0065
    else:
        state = (trinn2 - bunn) * 0.0065 + (assessed - trinn2) * 0.0075
    return round(muni + state, 2)


SINGLE_MARKET_VALUES = [
    2_000_000,   # assessed 1,600,000 <= 1,900,000 -> 0
    2_375_000,   # assessed 1,900,000 -> 0
    5_000_000,   # assessed 4,000,000 -> 21,000
    10_000_000,  # assessed 8,000,000 -> 61,000
    20_000_000,  # assessed 16,000,000 -> 141,000
    26_875_000,  # assessed 21,500,000 -> 196,000 (trinn 2 boundary)
    31_250_000,  # assessed 25,000,000 -> 234,500
    50_000_000,  # assessed 40,000,000 -> 399,500
]

MARRIED_MARKET_VALUES = [
    4_000_000,   # assessed 3,200,000 <= 3,800,000 -> 0
    4_750_000,   # assessed 3,800,000 -> 0
    5_000_000,   # assessed 4,000,000 -> 2,000
    20_000_000,  # assessed 16,000,000 -> 122,000
    53_750_000,  # assessed 43,000,000 -> 392,000 (trinn 2 boundary)
    62_500_000,  # assessed 50,000,000 -> 469,000
]


def points():
    out = []
    for mv in SINGLE_MARKET_VALUES:
        assessed = int(round(mv * 0.80))
        out.append(F.pt(
            'single_commercial',
            {'wages': 0, 'age': 45, 'married': False, 'ext': {'assets': [{'kind': 'other', 'value': assessed}]}},
            mv, {'4200': wealth_tax_2026(mv, False)}, [],
        ))
    for mv in MARRIED_MARKET_VALUES:
        assessed = int(round(mv * 0.80))
        out.append(F.pt(
            'married_commercial',
            {'wages': 0, 'age': 45, 'married': True, 'ext': {'assets': [{'kind': 'other', 'value': assessed}]}},
            mv, {'4200': wealth_tax_2026(mv, True)}, [],
        ))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
