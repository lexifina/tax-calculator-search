"""Saudi Arabia: ZATCA ZAKATY individual voluntary zakat (Route 3 official regulations & 2026 ZATCA release).
Sources (fetched, saved in raw/SA_zakaty/source.txt & ZAKAT_COLLECTION.pdf):
  - https://zatca.gov.sa/en/MediaCenter/News/Pages/Voluntary-Zakat-Zakaty-2026.aspx (18 Feb 2026 / updated 24 Aug 2026):
    ZATCA urges individuals to pay voluntary Zakat via ZAKATY (zakaty.zatca.gov.sa), covering cash, gold, silver,
    stocks, investment funds, and real estate held for trade; nisab linked to global gold/silver prices.
  - https://zatca.gov.sa/en/RulesRegulations/Documents/ZAKAT%20COLLECTION.pdf (Ministerial Decision No. 1007, 1445H):
    Article 15(1): "Zakat shall be levied at (2.5%) of Zakat Base for Hijri year."
  - Client-side JS (raw/SA_zakaty/main.29251949f7c130b5.js) confirms nisab threshold `595 * silverPrice` (595g silver).
Original calculator https://zakaty.zatca.gov.sa/ is not machine-readable.
Fixed-point adapter: SA individual voluntary zakat on net wealth is not modelled in SA household cases (which lack
zakatable asset/nisab inputs; SaGlobal/Zakat.lean covers corporate zakat on non-Saudi/Saudi mixed entities and notes
individual business-asset zakat is not modelled). Thus points() is empty and extra_points() records the 2.5% schedule.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SA_zakaty'
META = {
    'id': ID,
    'country': 'SA',
    'tax': 'ZAKATY individual voluntary zakat (2.5% of net zakatable wealth)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'SAR',
    'url': 'https://zakaty.zatca.gov.sa/',
    'headings': {'4200': 'Individual Zakat (SAR)'},
    'families': [
        {'name': 'individual_zakat', 'income_key': 'income', 'case': {'kind': 'household', 'family': 'single'}},
    ],
    'extra_inputs': {
        'zakatable_wealth': 'Net zakatable wealth (cash, gold, silver, shares/funds/real estate for trade) held for 1 Hijri year >= nisab (595g silver / 85g gold)',
    },
    'secondary_source': {
        'route': 3,
        'url': 'https://zatca.gov.sa/en/RulesRegulations/Documents/ZAKAT%20COLLECTION.pdf',
        'snapshot': '2026-08-24',
        'note': 'ZATCA 2026 ZAKATY release (Voluntary-Zakat-Zakaty-2026.aspx) and Implementing Regulation for Zakat Collection (MD 1007, Art. 15(1): 2.5% per Hijri year; 595g silver nisab).',
    },
}

INPUTS = {
    'zakatable_wealth': 'Net zakatable wealth above nisab (SAR)',
}


def snap(x):
    return int(round(x))


def points():
    # Individual zakat depends on net zakatable assets held >= 1 Hijri year (not salary income) and is not in household inputs.
    return []


def extra_points():
    # Representative net zakatable cash/wealth above nisab (~SAR 2,000-3,000 silver nisab at 2026 silver prices) -> 2.5% per Hijri year.
    pts = []
    for w in (5_000, 10_000, 50_000, 100_000, 500_000, 1_000_000):
        c = {'kind': 'household', 'family': 'single', 'income': 0, 'extra': {'zakatable_wealth': w}}
        pts.append(F.pt('individual_zakat', c, w, {'4200': round(w * 0.025, 2)}, []))
    return F.number(pts)


run = F.runner(ID, points)
