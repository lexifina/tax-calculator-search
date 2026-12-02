"""Finland: HE 98/2025 vp / 2026 Work Income Tax Credit (Työtulovähennys) & PIT (Route 3 official statutes).

Original URL:
  https://www.finlex.fi/fi/hallituksen-esitykset/2025/98

Official secondary sources (enacted 2026 statutes from HE 98/2025 vp; held copies in raw/FI_avoinomave9_alt/ and documented in raw/FI_finlex_010c/source.txt):
  - Laki vuoden 2026 tuloveroasteikosta (1140/2025): https://www.finlex.fi/fi/lainsaadanto/2025/1140
  - Laki tuloverolain muuttamisesta (1141/2025, TVL 106 § & 125 §): https://www.finlex.fi/fi/lainsaadanto/2025/1141
  - Tuloverolaki (1535/1992, TVL 95 § & 130 §): https://www.finlex.fi/fi/lainsaadanto/1992/1535
  - VNA 1026/2025 (sairaanhoitomaksu 1.10%, päivärahamaksu 0.88% >= 17,255 EUR): https://www.finlex.fi/fi/lainsaadanto/2025/1026
  - Laki 1111/2025 (työttömyysvakuutusmaksu 0.89%): https://www.finlex.fi/fi/lainsaadanto/2025/1111
  - Laki yleisradioverosta (484/2012 & 920/2024): https://www.finlex.fi/fi/lainsaadanto/2024/920
  - ETK TyEL 2026 (7.30%): https://www.etk.fi/tyo-ja-elakkeet-ulkomailla/vakuuttaminen/tyoelakemaksut/
  - Verohallinto 2026 kunnallisveroprosentit (Helsinki 5.30%): https://www.vero.fi/syventavat-vero-ohjeet/paatokset/47465/kuntien-ja-seurakuntien-tuloveroprosentit-vuonna-2026/
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'FI_finlex_010c'
META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Personal income tax and work income tax credit (työtulovähennys, TVL 125 §) 2026',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.finlex.fi/fi/hallituksen-esitykset/2025/98',
    'headings': {
        '1100': 'Valtion tulovero + kunnallisvero (Helsinki 5,30 %) + yleisradiovero, EUR',
        '2100': 'TyEL (7,30 %) + työttömyysvakuutusmaksu (0,89 %) + päivärahamaksu (0,88 %) + sairaanhoitomaksu (1,10 %), EUR',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'household': {'municipalRateBp': 530}}},
        {'name': 'senior66', 'income_key': 'wages', 'case': {'age': 66, 'household': {'municipalRateBp': 530}}},
        {'name': 'sole_parent_2', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [5, 10], 'household': {'municipalRateBp': 530}}},
        {'name': 'married_parent_2', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [5, 10], 'household': {'municipalRateBp': 530}}},
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.finlex.fi/fi/lainsaadanto/2025/1141',
        'snapshot': '2026 (Laki 1141/2025 & 1140/2025, from HE 98/2025 vp)',
        'note': (
            'Enacted 2026 Finnish statutes from HE 98/2025 vp (Laki 1140/2025 progressive PIT scale, '
            'Laki 1141/2025 TVL 106 § basic deduction & TVL 125 § työtulovähennys 18% up to EUR 3,430 '
            '+ EUR 105/210 per child + EUR 1,200 age 66+ with 2% taper EUR 35,000-50,550, plus '
            'VNA 1026/2025, Laki 1111/2025, Laki 920/2024, ETK TyEL 7.30%, Vero Helsinki 5.30%; '
            'held in raw/FI_avoinomave9_alt/).'
        ),
    },
}

STATE_BRACKETS_2026 = [
    (22_000.0, 0.1264),
    (32_600.0, 0.1900),
    (40_100.0, 0.3025),
    (52_100.0, 0.3325),
    (None, 0.3750),
]


def _round_half_up(x):
    return int(x + 0.5)


def fi_tax_2026(wages, age=40, children=(), married=False, mun_rate=0.0530):
    w = float(wages)
    tyel = round(w * 0.0730, 2) if 17 <= age <= 67 else 0.0
    unemp = round(w * 0.0089, 2) if 18 <= age <= 64 else 0.0
    daily = round(w * 0.0088, 2) if (w >= 17_255.0 and age < 68) else 0.0
    contrib = tyel + unemp + daily

    net_earned = max(0.0, w - min(w, 750.0))
    before_basic = max(0.0, net_earned - contrib)
    basic_cap = max(0.0, 4_265.0 - 0.18 * max(0.0, before_basic - 4_265.0))
    basic = min(before_basic, round(basic_cap, 2))
    ti = max(0.0, before_basic - basic)

    state0 = round(F.brackets(ti, STATE_BRACKETS_2026), 2)
    mun0 = 0.0 if ti < 10.0 else round(ti * mun_rate, 2)
    med0 = round(ti * 0.0110, 2)

    n_kids = sum(1 for a in children if int(a) < 18)
    child_inc = n_kids * (105.0 if married else 210.0)
    age_inc = 1_200.0 if age >= 66 else 0.0
    wc_max = 3_430.0 + child_inc + age_inc
    wc_base = min(wc_max, w * 0.18)
    taper_base = max(0.0, min(net_earned, 50_550.0) - 35_000.0)
    wc = max(0.0, round(wc_base - 0.02 * taper_base, 2))

    d_state = min(state0, wc)
    state = state0 - d_state
    rem = wc - d_state
    if rem > 0.0 and (mun0 + med0) > 0.0:
        d_mun = round(rem * mun0 / (mun0 + med0), 2)
        d_med = min(med0, rem - d_mun)
        mun = max(0.0, mun0 - d_mun)
        med = max(0.0, med0 - d_med)
    else:
        mun, med = mun0, med0

    yle = 0.0 if age < 18 else min(160.0, round(0.025 * max(0.0, net_earned - 15_150.0), 2))
    return {
        '1100': _round_half_up(state) + _round_half_up(yle) + _round_half_up(mun),
        '2100': _round_half_up(contrib + med),
    }


def points():
    pts = []
    wages_single = [4_265, 17_255, 22_000, 32_600, 35_000, 40_100, 50_550, 52_100, 80_000, 120_000]
    for w in wages_single:
        pts.append(F.pt('single', {'wages': w, 'age': 40, 'household': {'municipalRateBp': 530}}, w,
                        fi_tax_2026(w, age=40)))
    for w in [22_000, 35_000, 50_550, 80_000]:
        pts.append(F.pt('senior66', {'wages': w, 'age': 66, 'household': {'municipalRateBp': 530}}, w,
                        fi_tax_2026(w, age=66)))
    for w in [22_000, 35_000, 50_550, 80_000]:
        pts.append(F.pt('sole_parent_2', {'wages': w, 'age': 40, 'married': False, 'children': [5, 10],
                                          'household': {'municipalRateBp': 530}}, w,
                        fi_tax_2026(w, age=40, children=[5, 10], married=False)))
        pts.append(F.pt('married_parent_2', {'wages': w, 'age': 40, 'married': True, 'children': [5, 10],
                                             'household': {'municipalRateBp': 530}}, w,
                        fi_tax_2026(w, age=40, children=[5, 10], married=True)))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
