"""Slovenia: FURS 2026 Monthly General Personal Allowance Calculator
(Pripomoček za izračun splošne olajšave v letu 2026 pri izračunu akontacije dohodnine
od mesečnega dohodka iz delovnega razmerja).

Client-side JS calculator fetched from fu.gov.si (archived in raw/SI_fupripomocek4/page.html).
Exact JS logic verified against live page on 2026-12-03:
  bruto = parseFloat(val).toFixed(2)
  if bruto >= 1480.51 -> 462.66
  else if bruto == 0  -> 0
  else: calc = roundHalfUp(462.66 + (1736.03 - 1.17259 * bruto), 2); min(calc, bruto)
"""
import os, sys, math
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SI_fupripomocek4'
URL = (
    'https://www.fu.gov.si/davki_in_druge_dajatve/podrocja/dohodnina/'
    'dohodnina_dohodek_iz_zaposlitve/'
    'pripomocek_za_izracun_splosne_olajsave_v_letu_2026_pri_izracunu_akontacije_dohodnine_od_mesecnega_dohodka_iz_delovnega_razmerja/'
)

META = {
    'id': ID,
    'country': 'SI',
    'url': URL,
    'tax': 'Splošna olajšava 2026 (monthly general personal allowance for employment withholding)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'js-app',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'headings': {
        '1100': 'Splošna olajšava (mesečna, EUR)',
    },
    'families': [{'name': 'monthly_general_allowance'}],
    'notes': (
        'Client-side FURS calculator computing monthly splošna olajšava (ZDoh-2 Art. 111 / 2026 Lestvica). '
        'The SI model applies splošna olajšava inside 1100 incomeTax rather than exposing it as a standalone output head.'
    ),
}


def _js_round(value, decimals=2):
    # Matches JS: Number(Math.round(value + 'e' + decimals) + 'e-' + decimals)
    # In JS Math.round(x) = Math.floor(x + 0.5) for positive x.
    scaled = value * (10 ** decimals)
    return math.floor(scaled + 0.5) / (10 ** decimals)


def _calc_js(bruto_in):
    bruto = float(f'{float(bruto_in):.2f}')
    if bruto >= 1480.51:
        return 462.66
    if bruto == 0:
        return 0.0
    calc = _js_round(462.66 + (1736.03 - (1.17259 * bruto)), 2)
    if calc > bruto:
        return bruto
    return calc


def points(year=2026):
    pts = []
    edges = [0.0, 1012.00, 1480.51]
    amounts = [
        0.0, 500.0, 1000.0, 1011.0, 1012.0, 1013.0,
        1200.0, 1400.0, 1480.50, 1480.51, 1480.52,
        2000.0, 3500.0, 10000.0,
    ]
    for b in amounts:
        c = {'age': 40, 'wages': round(b * 12, 2), 'monthly_bruto': b}
        pts.append(F.pt('monthly_general_allowance', c, b, {'1100': _calc_js(b)}, edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
