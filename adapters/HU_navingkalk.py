"""Hungary: NAV Ingatlan-átruházási kalkulátor (2026) — Personal Income Tax (SZJA) on real estate capital gains.
Calculator URL: https://nav.gov.hu/ugyfeliranytu/kalkulatorok/ing_kalk
JS module: raw/HU_navingkalk/kalk_1_2.js & utils.js (IngatlanKalkulator1_2, atruhazasEv=2026).
Statutory basis: 1995. évi CXVII. törvény (Szja tv.) § 62 (1), (4) and § 8 (1):
  - Deductible costs: acquisition cost, value-increasing improvements, transfer expenses.
  - Taxable gain reduction by holding years (te = transfer year - acquisition year):
      te < 2: 100%, te = 2: 90%, te = 3: 60%, te = 4: 30%, te >= 5: 0%.
  - Tax rate: 15% of taxable gain (jovedelem * 0.15, rounded to nearest HUF).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'HU_navingkalk'
URL = 'https://nav.gov.hu/ugyfeliranytu/kalkulatorok/ing_kalk'

META = {
    'id': ID,
    'country': 'HU',
    'tax': 'Personal income tax on real estate capital gain (Ingatlan-átruházás SZJA)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'points': True,
    'currency': 'HUF',
    'url': URL,
    'headings': {'1100': 'Personal income tax on real estate capital gain (Szja tv. §§ 62, 8), HUF'},
    'families': [
        {'name': 'held_0y', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
        {'name': 'held_1y', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
        {'name': 'held_2y', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
        {'name': 'held_3y', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
        {'name': 'held_4y', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
        {'name': 'held_5y', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
        {'name': 'loss_or_zero', 'income_key': 'gain', 'case': {'kind': 'household', 'status': 'single'}},
    ],
    'law_urls': ['https://njt.jog.gov.hu/jogszabaly/1995-117-00-00'],
    'law_keywords': ['62. §', '8. §', 'ingatlan', 'átruházás', '15 százalék'],
    'note': 'NAV ing_kalk (kalk_1_2.js + utils.js) for 2026 real estate transfer; 15% SZJA on 100/90/60/30/0% of net gain.',
}

INPUTS = {
    'real estate disposal proceeds & cost (HUF)': 'ext.disposals[{kind: realEstate, proceeds, cost, heldMonths, date}]',
}


def nav_ing_calc(bevetel, szerzes_ktg, erteknov_beruhazas=0, erteknov_allag=0, ertekesites_ktg=0, te=0):
    elszamolhato_beruhazas = erteknov_beruhazas
    if erteknov_allag <= bevetel * 0.05:
        elszamolhato_beruhazas -= erteknov_allag
    koltseg = szerzes_ktg + elszamolhato_beruhazas + ertekesites_ktg
    sz = max(0, bevetel - koltseg)
    if te < 2:
        jovedelem = sz
    elif te == 2:
        jovedelem = sz * 0.9
    elif te == 3:
        jovedelem = sz * 0.6
    elif te == 4:
        jovedelem = sz * 0.3
    else:
        jovedelem = 0.0
    ado = round(jovedelem * 0.15)
    return float(ado)


AMOUNTS = [10_000_000, 30_000_000, 60_000_000, 100_000_000]
FAMILIES = [
    ('held_0y', 0, 3),
    ('held_1y', 1, 12),
    ('held_2y', 2, 24),
    ('held_3y', 3, 36),
    ('held_4y', 4, 48),
    ('held_5y', 5, 60),
]


def points():
    out = []
    for fam, te, held_months in FAMILIES:
        for gain in AMOUNTS:
            cost = gain
            proceeds = 2 * gain
            case = {
                'kind': 'household',
                'status': 'single',
                'age': 35,
                'household': {'date': '2026-06-01'},
                'ext': {'disposals': [{
                    'kind': 'realEstate',
                    'proceeds': proceeds,
                    'cost': cost,
                    'heldMonths': held_months,
                    'date': '2026-06-01',
                }]},
            }
            ado = nav_ing_calc(proceeds, cost, te=te)
            out.append(F.pt(fam, case, gain, {'1100': ado}))
    # Zero / net loss case
    for proceeds, cost in [(20_000_000, 20_000_000), (20_000_000, 25_000_000)]:
        case = {
            'kind': 'household',
            'status': 'single',
            'age': 35,
            'household': {'date': '2026-06-01'},
            'ext': {'disposals': [{
                'kind': 'realEstate',
                'proceeds': proceeds,
                'cost': cost,
                'heldMonths': 12,
                'date': '2026-06-01',
            }]},
        }
        out.append(F.pt('loss_or_zero', case, max(0, proceeds - cost), {'1100': nav_ing_calc(proceeds, cost, te=1)}))
    return F.number(out)


run = F.runner(ID, points, raw_name='kalk_1_2.js')


def snap(x):
    return int(round(x))
