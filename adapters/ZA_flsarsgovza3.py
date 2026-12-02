"""South Africa: Property Transfer Duty for 2026/27 (1 March 2026 - 28 February 2027).
Original URL: https://www.sars.gov.za/tax-rates/transfer-duty/
Official alternative URL: https://archive.treasury.gov.za/documents/National%20Budget/2026/sars/Budget%202026%20Tax%20guide.pdf
(National Treasury / SARS Budget 2026 Tax Guide, Transfer Duty table):
- R1 - R1,210,000: 0%
- R1,210,001 - R1,663,800: 3% above R1,210,000
- R1,663,801 - R2,329,300: R13,614 + 6% above R1,663,800
- R2,329,301 - R2,994,800: R53,544 + 8% above R2,329,300
- R2,994,801 - R13,310,000: R106,784 + 11% above R2,994,800
- R13,310,001 and above: R1,241,456 + 13% above R13,310,000
Fixed-point adapter (b01, 2026-11-30). Source saved in raw/ZA_flsarsgovza3_alt/tax_guide_2026.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'ZA_flsarsgovza3'
META = {
    'id': ID,
    'country': 'ZA',
    'tax': 'Transfer Duty on property acquisitions (Budget 2026 Tax Guide)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'ZAR',
    'url': 'https://archive.treasury.gov.za/documents/National%20Budget/2026/sars/Budget%202026%20Tax%20guide.pdf',
    'headings': {'4400': 'Transfer duty on acquisition of property (ZAR)'},
    'families': [
        {'name': 'home_transfer', 'income_key': 'price', 'case': {'kind': 'transfer', 'asset_kind': 'home'}},
    ],
    'law_urls': ['https://archive.treasury.gov.za/documents/National%20Budget/2026/sars/Budget%202026%20Tax%20guide.pdf'],
}
INPUTS = {'Value of Property (ZAR)': 'price'}


def transfer_duty(price):
    if price <= 1_210_000:
        return 0
    if price <= 1_663_800:
        return round((price - 1_210_000) * 0.03)
    if price <= 2_329_300:
        return round(13_614 + (price - 1_663_800) * 0.06)
    if price <= 2_994_800:
        return round(53_544 + (price - 2_329_300) * 0.08)
    if price <= 13_310_000:
        return round(106_784 + (price - 2_994_800) * 0.11)
    return round(1_241_456 + (price - 13_310_000) * 0.13)


PRICES = [500_000, 1_210_000, 1_500_000, 1_663_800, 2_000_000, 2_329_300, 2_500_000, 2_994_800, 5_000_000, 13_310_000, 20_000_000]


def points():
    out = []
    for p in PRICES:
        out.append(F.pt('home_transfer', {'kind': 'transfer', 'asset_kind': 'home', 'price': p}, p, {'4400': transfer_duty(p)}, []))
    return F.number(out)


run = F.runner(ID + '_alt', points)


def snap(x):
    return int(round(x))
