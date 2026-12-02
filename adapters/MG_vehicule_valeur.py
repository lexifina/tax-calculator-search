"""Madagascar: DGI Vehicle Valuation & Registration Duty Simulator (vehicule.impots.mg, 2026).
Original URL: https://vehicule.impots.mg/.
Secondary source (Route 3 / same authority HTTP):
  - http://vehicule.impots.mg/ (HTTP 200)
  - http://vehicule.impots.mg/js/jquery.global.evaluate.js (saved in raw/MG_vehicule_valeur/evaluate.js)
  - http://vehicule.impots.mg/inc-ajax.php (sampled in raw/MG_vehicule_valeur/ajax_samples.json, 2026-12-01)

Official simulator formula (evaluate.js):
  - coeff_droit = 0.05 (5%) for 'vp' (voiture particulière) and 'moto'
  - coeff_droit = 0.02 (2%) for 'vu' (véhicule utilitaire) and 'remorque'
  - admin_value = inc-ajax.php admin_value * 1000 (sample age=5, cv=8, km=50000, marque=1: vp_autres = 7,899,000 MGA; vu_autres = 12,837,000 MGA)
  - retained_value = max(declared_value, admin_value)
  - droit_value = round((retained_value * coeff_droit) / 1000) * 1000  (JS toFixed(0) * 1000)

Fixed-point adapter: the MG KEPT model supports only immovable property transfers (transfer: 'property')
and returns empty heads for {'kind': 'vehicle', ...} (vehicle duty unmodelled). Thus points() returns []
and extra_points() records the official DGI vehicle registration duty schedule.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'MG_vehicule_valeur'
URL = 'https://vehicule.impots.mg/'
HTTP_URL = 'http://vehicule.impots.mg/'

META = {
    'id': ID,
    'country': 'MG',
    'tax': "Droit d'enregistrement des véhicules (simulateur DGI)",
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'MGA',
    'url': URL,
    'headings': {
        '4400': "Droit d'enregistrement des véhicules (MGA)",
    },
    'families': [
        {'name': 'vp_5pct', 'income_key': 'price', 'case': {'kind': 'vehicle', 'extra': {'genre': 'vp_autres'}}},
        {'name': 'vu_2pct', 'income_key': 'price', 'case': {'kind': 'vehicle', 'extra': {'genre': 'vu_autres'}}},
    ],
    'extra_inputs': {
        'genre': 'vp_4x4 / vp_autres / moto_ (5%) vs vu_4x4 / vu_autres / remorque_ (2%)',
        'admin_value': 'DGI administrative value from inc-ajax.php (MGA)',
    },
    'secondary_source': {
        'route': 3,
        'url': HTTP_URL,
        'snapshot': '2026-12-01',
        'note': 'DGI official simulator over HTTP (http://vehicule.impots.mg/ + evaluate.js + inc-ajax.php samples): 5% VP/moto, 2% VU/remorque on max(declared, admin_value), rounded to 1,000 MGA.',
    },
}

INPUTS = {
    'price': 'Declared vehicle price (MGA)',
    'genre': 'Vehicle category (vp/moto 5%, vu/remorque 2%)',
}


def snap(x):
    return int(round(x))


def _js_to_fixed0(v):
    return int(math.floor(v + 0.5))


def _droit(price, admin_value, coeff_droit):
    retained = max(price, admin_value)
    return _js_to_fixed0((retained * coeff_droit) / 1000.0) * 1000


def points():
    # MG KEPT model only models immovable property transfer under 4400; vehicle registration duty is unmodelled.
    return []


def extra_points():
    pts = []
    # Sampled DGI admin_value (age=5, cv=8, km=50000, marque=1): vp_autres = 7,899,000 MGA; vu_autres = 12,837,000 MGA
    vp_admin = 7_899_000
    vu_admin = 12_837_000
    for p in (5_000_000, 7_899_000, 15_000_000, 50_000_000):
        c = {'kind': 'vehicle', 'price': p, 'extra': {'genre': 'vp_autres', 'admin_value': vp_admin}}
        pts.append(F.pt('vp_5pct', c, p, {'4400': _droit(p, vp_admin, 0.05)}, []))
    for p in (5_000_000, 12_837_000, 25_000_000, 60_000_000):
        c = {'kind': 'vehicle', 'price': p, 'extra': {'genre': 'vu_autres', 'admin_value': vu_admin}}
        pts.append(F.pt('vu_2pct', c, p, {'4400': _droit(p, vu_admin, 0.02)}, []))
    return F.number(pts)


run = F.runner(ID, points)
