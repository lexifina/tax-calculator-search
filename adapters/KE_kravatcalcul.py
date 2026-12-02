"""Kenya: KRA VAT Calculator (16% standard VAT — add VAT & remove VAT).
Original URL: https://www.kra.go.ke/individual/calculate-tax/calculating-tax/vat-calculator
Secondary source (Route 2): copy of KRA calculator page and client JS:
  - 20250109120147id_ (wb_dec.html): default vat_rate = 16
  - 20250523165605id_ (vat.js): exact JS calculation logic
Saved in raw/KE_kravatcalcul/wb_dec.html and raw/KE_kravatcalcul/vat.js.
Fixed-point adapter (b03, 2026-12-01).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'KE_kravatcalcul'
ORIG_URL = 'https://www.kra.go.ke/individual/calculate-tax/calculating-tax/vat-calculator'
ARCHIVE_JS_URL = 'https://www.kra.go.ke/templates/kra/js/vat.js'

HEADING = '5111:Value Added Tax'

META = {
    'id': ID,
    'country': 'KE',
    'url': ORIG_URL,
    'tax': 'Value Added Tax (VAT at 16% standard rate — add & remove)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'vat',
    'case_kind': 'household',
    'points': True,
    'currency': 'KES',
    'headings': {
        HEADING: 'Value Added Tax [5111] (KES)',
    },
    'families': [
        {'name': 'vat_add_exclusive', 'income_key': 'ext.consumption[0].amount',
         'case': {'ext': {'consumption': [{'kind': 'other', 'amount': 0, 'vatIncluded': False}]}}},
        {'name': 'vat_remove_inclusive', 'income_key': 'ext.consumption[0].amount',
         'case': {'ext': {'consumption': [{'kind': 'other', 'amount': 0, 'vatIncluded': True}]}}},
    ],
    'secondary_source': {
        'route': 2,
        'url': ARCHIVE_JS_URL,
        'snapshot': '2025-05-23 (vat.js sha256 8136843fcff62f3096a74a4bb8a88375516605cffc99c768ed1821cd056434e1; wb_dec.html 20250109120147)',
        'note': 'Ported exact client-side JS from KRA vat.js (add: net=(rate+100)*amt/100, vat=net-amt; remove: net=Math.round(amt/((rate+100)/100)), vat=Math.round(amt-net)) with rate=16% (VAT Act Cap 476 s 5(2)(b)).',
    },
    'law_urls': [
        'https://new.kenyalaw.org/akn/ke/act/2013/35/eng@2024-07-01',
        ARCHIVE_JS_URL,
    ],
    'law_keywords': ['16%', 'Value Added Tax Act', 'standard rate', 'taxable supply'],
}


def kra_vat_js(amount, rate=16, mode='add'):
    """Exact port of KRA templates/kra/js/vat.js (20250523165605)."""
    if mode == 'add':
        net = ((rate + 100) * amount) / 100.0
        vat = net - amount
        return round(vat, 2)
    # mode == 'remove': JS Math.round(x) rounds half towards +inf
    def js_round(x):
        return int(x + 0.5)
    net = js_round(amount / ((rate + 100) / 100.0))
    vat = js_round(amount - net)
    return float(vat)


AMOUNTS = [100, 500, 1_000, 2_500, 5_000, 10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000]


def points(year=2026):
    pts = []
    for amt in AMOUNTS:
        c_add = {'ext': {'consumption': [{'kind': 'other', 'amount': amt, 'vatIncluded': False}]}}
        pts.append(F.pt('vat_add_exclusive', c_add, amt, {HEADING: kra_vat_js(amt, 16, 'add')}, [0]))
        c_rem = {'ext': {'consumption': [{'kind': 'other', 'amount': amt, 'vatIncluded': True}]}}
        pts.append(F.pt('vat_remove_inclusive', c_rem, amt, {HEADING: kra_vat_js(amt, 16, 'remove')}, [0]))
    return F.number(pts)


run = F.runner(ID, points, raw_name='vat.js')
