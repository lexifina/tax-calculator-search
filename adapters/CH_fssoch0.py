"""Switzerland (Solothurn / SO): Steuertarife für die Vermögenssteuer 2026 (einfache Staatssteuer, 100 %).
URL: https://so.ch/fileadmin/internet/fd/fd-ksta/pdf/np/Steuertarife_2026.pdf
Fixed-point adapter. Source saved once: raw/CH_fssoch0/source.txt.
Note: Page 1 of Steuertarife_2026.pdf states Staatssteuer Steuerfuss 104 %; the published
Vermögenssteuer scale is the statutory einfache Steuer (100 % base), same basis as CH_vdbarc3a8m.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_fssoch0'
HEAD = '4200'
URL = 'https://so.ch/fileadmin/internet/fd/fd-ksta/pdf/np/Steuertarife_2026.pdf'

# Steuertarife für die Vermögenssteuer 2026 (Steuertarife_2026.pdf, p. 1):
# 0,75 ‰ von den ersten CHF 50'000
# 1,00 ‰ von den nächsten CHF 50'000
# 1,25 ‰ von den nächsten CHF 50'000
# 1,00 ‰ von den nächsten CHF 850'000
# 1,40 ‰ von den nächsten CHF 1'000'000
# 1,50 ‰ von den nächsten CHF 1'000'000
# Ab CHF 3'000'000 beträgt die Steuer 1,3 ‰.
BRACKETS = [
    (50_000, 0.00075),
    (50_000, 0.00100),
    (50_000, 0.00125),
    (850_000, 0.00100),
    (1_000_000, 0.00140),
    (1_000_000, 0.00150),
]

AMOUNTS = [
    25_000, 50_000, 75_000, 100_000, 125_000, 150_000,
    250_000, 500_000, 750_000, 1_000_000,
    1_500_000, 2_000_000, 2_500_000, 3_000_000, 4_000_000, 5_000_000,
]

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Solothurn Steuertarife für die Vermögenssteuer 2026 (einfache Steuer 100 %)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Einfache Vermögenssteuer (Kanton SO, 100 %, 2026)'},
    'families': [
        {
            'name': 'single_so_wealth',
            'income_key': 'wages',
            'case': {'age': 40, 'married': False, 'children': [], 'wages': 0, 'household': {'region': 'SO'}},
        },
    ],
    'range': [25_000, 5_000_000],
    'step': 25_000,
    'edges': [50_000, 100_000, 150_000, 1_000_000, 2_000_000, 3_000_000],
    'note': 'Solothurn 2026 Vermögenssteuer einfache Steuer (100 % base; Staatssteuer Steuerfuss 104 %); CHF 25k..5M.',
}


def _wealth_tax(amt):
    if amt >= 3_000_000:
        return round(amt * 0.0013, 2)
    rem = amt
    tax = 0.0
    for width, rate in BRACKETS:
        take = min(rem, width)
        tax += take * rate
        rem -= take
        if rem <= 0:
            break
    return round(tax, 2)


def points():
    pts = []
    for amt in AMOUNTS:
        tax = _wealth_tax(amt)
        case = {
            'age': 40,
            'married': False,
            'children': [],
            'wages': 0,
            'household': {'region': 'SO'},
            'ext': {'assets': [{'kind': 'financial', 'value': amt}]},
        }
        pts.append(F.pt('single_so_wealth', case, amt, {HEAD: tax},
                        note=f'SO einfache Vermögenssteuer 2026 on CHF {amt:,}: CHF {tax:,.2f}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
