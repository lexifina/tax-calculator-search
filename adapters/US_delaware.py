"""Delaware Realty Transfer Tax Return (Form RTT-TAX, Rev. 20241022, interactive PDF).

Official source:
  https://revenuefiles.delaware.gov/2024/Business_Tax_Forms_2024_2025/RTT-TAX_2024-01_PaperInteractive.pdf
  (linked from https://revenue.delaware.gov/business-tax-forms/ as the current Form RTT-TAX;
   PDF ModDate 2025-01-14, Revision 20241022).

Embedded Acrobat JavaScript formulas extracted verbatim from Form RTT-TAX (Part C):
  - ln04 (Greater of Line 2 consideration or Line 3 highest assessed value):
      max(ln02, ln03)
  - Line 5 (printed static non-editable value):
      4.0  ("% rate of total Realty Transfer Tax due to the State, county, and/or municipality")
  - ln06: user input "% rate of Realty Transfer Tax due to the county or municipality"
  - ln07: user input "% rate reduction for contracts executed prior to 8/1/17" (0 for 2026)
  - ln08 (State RTT rate, obj 109 /C 1298):
      event.value = 4 -(parseFloat(0+a) + parseFloat(0+b));   // a=ln06, b=ln07
  - ln09 (Delaware Realty Transfer Tax Before Credits, obj 107 /C 1312):
      event.value = (parseFloat(0+a)*parseFloat(0+b))/100;    // a=ln04, b=ln08

Note: Line 12 (First Time Home Buyers Credit from Form RTT-SCH Line 4) and Line 13
(Exclusions and Credits, including < $100 Part D exempt conveyances) are manually
entered on Form RTT-TAX rather than calculated by the PDF, so all fixed points here
cover non-exempt conveyances (price >= $100, non-first-time buyer, 2026 contract: ln07=0).
"""
from adapters import _fixed as F

ID = 'US_delaware'
URL = 'https://revenuefiles.delaware.gov/2024/Business_Tax_Forms_2024_2025/RTT-TAX_2024-01_PaperInteractive.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Delaware Realty Transfer Tax (Form RTT-TAX, 30 Del. C. Ch. 54)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'fixed-point',
    'points': True,
    'case_kind': 'transfer',
    'currency': 'USD',
    'headings': {
        '4400': 'Delaware state realty transfer tax before credits (Form RTT-TAX Line 9, USD)',
    },
    'families': [
        {
            'name': 'de_rtt_local_1_5',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'DE',
                'usState': 'DE',
                'date': '2026-06-15',
                'first_home': False,
                'localFullRttEnacted': True,
                'localRttRate': 1.5,
                'isConstructionContract': False,
            },
        },
        {
            'name': 'de_rtt_local_1_0',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'DE',
                'usState': 'DE',
                'date': '2026-06-15',
                'first_home': False,
                'localFullRttEnacted': False,
                'localRttRate': 1.0,
                'isConstructionContract': False,
            },
        },
        {
            'name': 'de_rtt_no_local',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'DE',
                'usState': 'DE',
                'date': '2026-06-15',
                'first_home': False,
                'localFullRttEnacted': False,
                'localRttRate': 0.0,
                'isConstructionContract': False,
            },
        },
        {
            'name': 'de_rtt_local_0_5',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'DE',
                'usState': 'DE',
                'date': '2026-06-15',
                'first_home': False,
                'localFullRttEnacted': False,
                'localRttRate': 0.5,
                'isConstructionContract': False,
            },
        },
        {
            'name': 'de_rtt_local_1_25',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'DE',
                'usState': 'DE',
                'date': '2026-06-15',
                'first_home': False,
                'localFullRttEnacted': False,
                'localRttRate': 1.25,
                'isConstructionContract': False,
            },
        },
    ],
    'range': [100, 5000000],
    'step': 1000,
    'edges': [100, 10000, 100000, 400000, 500000, 1000000, 5000000],
    'law_urls': [
        'https://delcode.delaware.gov/title30/c054/sc01/index.html',
        'https://revenue.delaware.gov/business-tax-forms/',
    ],
    'law_keywords': ['30 Del. C. 5402', 'Realty Transfer Tax', 'RTT-TAX'],
}

INPUTS = {
    'ln02 (consideration)': 'case.price',
    'ln03 (assessed value)': 'case.assessed (defaults to case.price)',
    'ln06 (county/municipal RTT % rate)': 'case.localRttRate',
    'ln07 (pre-8/1/2017 contract reduction)': '0.0 (2026 conveyance)',
}


def _form_rtt_tax_ln09(price, local_rate, assessed=None, pre_2017_red=0.0):
    """Exact transcription of Form RTT-TAX PDF JavaScript (ln04, ln08, ln09)."""
    ln04 = max(float(price), float(assessed if assessed is not None else price))
    ln08 = 4.0 - (float(local_rate) + float(pre_2017_red))
    ln09 = (ln04 * ln08) / 100.0
    return round(ln09, 2)


EDGES = META['edges']


def points():
    pts = []
    specs = [
        ('de_rtt_local_1_5', True, 1.5, [100, 50000, 100000, 250000, 400000, 500000, 1000000, 5000000]),
        ('de_rtt_local_1_0', False, 1.0, [100000, 400000, 500000, 1000000]),
        ('de_rtt_no_local', False, 0.0, [100, 100000, 400000, 500000, 1000000]),
        ('de_rtt_local_0_5', False, 0.5, [100000, 400000, 500000, 1000000]),
        ('de_rtt_local_1_25', False, 1.25, [100000, 400000, 500000, 1000000]),
    ]
    for fam, full_enacted, local_rate, prices in specs:
        for pr in prices:
            case = {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'DE',
                'usState': 'DE',
                'date': '2026-06-15',
                'price': pr,
                'first_home': False,
                'localFullRttEnacted': full_enacted,
                'localRttRate': local_rate,
                'isConstructionContract': False,
            }
            val = _form_rtt_tax_ln09(pr, local_rate)
            pts.append(F.pt(fam, case, pr, {'4400': val},
                            edges=EDGES,
                            note=f'ln06={local_rate}% -> ln08={4.0 - local_rate:.2f}%'))
    return F.number(pts)


run = F.runner(ID, points)
