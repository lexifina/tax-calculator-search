"""Ireland: Revenue Commissioners 'Notes for Guidance - Stamp Duties Consolidation Act 1999' (as amended to Finance Act 2024), Schedule 1.
URL: https://www.revenue.ie/en/tax-professionals/documents/notes-for-guidance/stamp-duty/2024/schedules-appendices.pdf
Fixed-point adapter (calc4 transfer). Source saved once: raw/IE_flrevenueie7/source.txt.

Statutory rates (Schedule 1, Paragraph (1)(b)(i) & (4) SDCA 1999 as amended by Finance Act 2024):
- Residential property:
  * 1% on consideration up to €1,000,000
  * 2% on consideration exceeding €1,000,000 up to €1,500,000
  * 6% on consideration exceeding €1,500,000
- Non-residential property (land/commercial):
  * 7.5% flat on any consideration.

Published worked examples in Revenue Guidance (Schedule 1, pages 8-9):
- Example 2, Lot 2 (residential): €290,000 -> €2,900
- Example 2, Lot 1 (residential): €940,000 -> €9,400
- Example 1 (aggregate residential): €1,350,000 -> €17,000 (€10,000 + €7,000)
- Example 3 (residential): €2,200,000 -> €62,000 (€10,000 + €10,000 + €42,000)
- Example 1 (non-residential shop): €400,000 x 7.5% = €30,000
- Example 2 (non-residential bakery): €165,000 x 7.5% = €12,375
- Example 3 (non-residential shop): €185,000 x 7.5% = €13,875
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IE_flrevenueie7'
META = {
    'id': ID,
    'country': 'IE',
    'tax': 'Stamp Duty on Conveyances or Transfers on Sale (residential and non-residential property)',
    'tax_year': '2025 (Finance Act 2024)',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.revenue.ie/en/tax-professionals/documents/notes-for-guidance/stamp-duty/2024/schedules-appendices.pdf',
    'headings': {'4400': 'Stamp Duty on Property Conveyance/Transfer (OECD 4400)'},
    'families': [
        {'name': 'residential', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'date': '2025-09-15', 'buyer': 'individual'}},
        {'name': 'non_residential', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'land', 'date': '2025-09-15', 'buyer': 'individual'}},
    ],
    'law_urls': ['https://www.revenue.ie/en/tax-professionals/documents/notes-for-guidance/stamp-duty/2024/schedules-appendices.pdf'],
    'law_keywords': ['Stamp Duties Consolidation Act 1999', 'Schedule 1', 'conveyance on sale', 'residential property', 'non-residential property', 'Finance Act 2024'],
}

INPUTS = {
    'consideration': 'price',
    'propertyType': 'asset_kind (home=residential, land=non-residential)',
}

RES_BRACKETS = [(1_000_000, 0.01), (1_500_000, 0.02), (None, 0.06)]
NON_RES_RATE = 0.075

RES_PRICES = [
    100_000, 290_000, 300_000, 500_000, 800_000, 940_000, 1_000_000,
    1_200_000, 1_350_000, 1_500_000, 2_000_000, 2_200_000, 2_500_000, 3_000_000
]

NON_RES_PRICES = [
    100_000, 165_000, 185_000, 400_000, 500_000, 1_000_000, 2_000_000
]


def points():
    pts = []
    # Residential points
    for p in RES_PRICES:
        duty = F.brackets(p, RES_BRACKETS)
        case = {'kind': 'transfer', 'transfer': 'property', 'price': p, 'asset_kind': 'home', 'date': '2025-09-15', 'buyer': 'individual'}
        pts.append(F.pt('residential', case, p, {'4400': duty}, edges=[1_000_000, 1_500_000]))

    # Non-residential points
    for p in NON_RES_PRICES:
        duty = p * NON_RES_RATE
        case = {'kind': 'transfer', 'transfer': 'property', 'price': p, 'asset_kind': 'land', 'date': '2025-09-15', 'buyer': 'individual'}
        pts.append(F.pt('non_residential', case, p, {'4400': duty}, edges=[]))

    return F.number(pts)


run = F.runner(ID, points, raw_name='source.txt')
