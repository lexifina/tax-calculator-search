"""Finland: Verohallinto Gross Income Calculator 2026 (statutory alternative).
Original URL (404): https://avoinomavero.vero.fi/?Language=FIN&Link=GrossIncome
Official 2026 statutory sources (Finlex, Vero, Eläketurvakeskus):
  - Laki vuoden 2026 tuloveroasteikosta (1140/2025): https://www.finlex.fi/fi/lainsaadanto/2025/1140
  - Laki tuloverolain muuttamisesta (1141/2025, TVL 106 § / 125 §): https://www.finlex.fi/fi/lainsaadanto/2025/1141
  - Tuloverolaki (1535/1992, TVL 95 § / 130 §): https://www.finlex.fi/fi/lainsaadanto/1992/1535
  - VNA 1026/2025 (sairausvakuutusmaksu 1.10%, päivärahamaksu 0.88% >= 17,255 EUR): https://www.finlex.fi/fi/lainsaadanto/2025/1026
  - Laki 1111/2025 (työttömyysvakuutusmaksu 0.89%): https://www.finlex.fi/fi/lainsaadanto/2025/1111
  - Laki yleisradioverosta (484/2012 & 920/2024): https://www.finlex.fi/fi/lainsaadanto/2012/484
  - ETK TyEL 2026 (7.30%): https://www.etk.fi/tyo-ja-elakkeet-ulkomailla/vakuuttaminen/tyoelakemaksut/
  - Verohallinto 2026 kunnallisveroprosentit (Helsinki 5.30%): https://www.vero.fi/syventavat-vero-ohjeet/paatokset/47465/kuntien-ja-seurakuntien-tuloveroprosentit-vuonna-2026/
Fixed-point adapter (b01, 2026-11-30). Sources saved in raw/FI_avoinomave7_alt/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F
from FI_avoinomave9 import fi_tax_2026

ID = 'FI_avoinomave7'
META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Bruttotulolaskuri: tulovero, kunnallisvero, yleisradiovero ja työntekijän maksut 2026',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.finlex.fi/fi/lainsaadanto/2025/1140',
    'headings': {
        '1100': 'Valtion tulovero + kunnallisvero (Helsinki 5,30 %) + yleisradiovero, EUR',
        '2100': 'TyEL (7,30 %) + työttömyysvakuutusmaksu (0,89 %) + päivärahamaksu (0,88 %) + sairaanhoitomaksu (1,10 %), EUR',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'household': {'municipalRateBp': 530}}},
        {'name': 'senior66', 'income_key': 'wages', 'case': {'age': 66, 'household': {'municipalRateBp': 530}}},
    ],
    'law_urls': [
        'https://www.finlex.fi/fi/lainsaadanto/2025/1140',
        'https://www.finlex.fi/fi/lainsaadanto/2025/1141',
        'https://www.finlex.fi/fi/lainsaadanto/1992/1535',
        'https://www.finlex.fi/fi/lainsaadanto/2025/1026',
        'https://www.finlex.fi/fi/lainsaadanto/2025/1111',
        'https://www.finlex.fi/fi/lainsaadanto/2012/484',
        'https://www.finlex.fi/fi/lainsaadanto/2024/920',
        'https://www.etk.fi/tyo-ja-elakkeet-ulkomailla/vakuuttaminen/tyoelakemaksut/',
        'https://www.vero.fi/syventavat-vero-ohjeet/paatokset/47465/kuntien-ja-seurakuntien-tuloveroprosentit-vuonna-2026/',
    ],
}
INPUTS = {
    'palkkatulo (wages, EUR)': 'wages',
    'ikä (age)': 'age',
    'kunnallisveroprosentti (Helsinki 5.30%)': 'household.municipalRateBp',
}


def points():
    pts = []
    for w in [12_000, 17_000, 17_255, 22_000, 30_000, 40_100, 52_100, 75_000, 100_000, 150_000]:
        pts.append(F.pt('single', {'wages': w, 'age': 40, 'household': {'municipalRateBp': 530}}, w,
                        fi_tax_2026(w, age=40)))
    for w in [30_000, 50_000, 75_000]:
        pts.append(F.pt('senior66', {'wages': w, 'age': 66, 'household': {'municipalRateBp': 530}}, w,
                        fi_tax_2026(w, age=66)))
    return F.number(pts)


run = F.runner(ID + '_alt', points)


def snap(x):
    return int(round(x))
