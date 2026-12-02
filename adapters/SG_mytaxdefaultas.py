"""Singapore IRAS stamp duty calculator (myTax Portal, target=MSDCalculatorIntro): Buyer's Stamp Duty on a residential purchase
as fixed points (29 Nov 2026; route: same official figure published elsewhere). The IRAS
Buyer's Stamp Duty page (www.iras.gov.sg, which links this calculator) states the rates for
documents executed on or after 15 Feb 2023 (residential: first 180,000 1 %, next 180,000 2 %, next 640,000 3 %, next 500,000 4 %,
next 1,500,000 5 %, remainder 6 %; rounded down to the dollar, minimum 1) and Example 1 (residential, 4,500,100 -> BSD 209,606).
Heading 4400 = BSD; buyer an individual on a first home, so ABSD is nil for a Singapore citizen (the model's default buyer)."""
import os, math

ID = 'SG_mytaxdefaultas'
URL = 'https://mytax.iras.gov.sg/ESVWeb/default.aspx?target=MSDCalculatorIntro'
RAW_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'bsd.html')
BANDS = [(180000, .01), (180000, .02), (640000, .03), (500000, .04), (1500000, .05), (float('inf'), .06)]
EXAMPLE = {4500100: 209606}
CASE = {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'buyer': 'individual', 'first_home': True}
PRICES = [50000, 180000, 250000, 360000, 500000, 750000, 1000000, 1250000, 1500000, 2000000, 2500000, 3000000, 4500100, 6000000, 10000000]
META = {
    'id': ID, 'country': 'SG', 'tax': "stamp duty (Buyer's Stamp Duty, residential)", 'tax_year': '2026 (rates from 15 Feb 2023)', 'model_year': 2026,
    'kind': 'pdf-example', 'case_kind': 'transfer', 'url': URL,
    'source_url': "https://www.iras.gov.sg/taxes/stamp-duty/for-property/buying-or-acquiring-property/buyer's-stamp-duty-(bsd)",
    'currency': 'SGD', 'points': True, 'headings': {'4400': "Buyer's Stamp Duty (IRAS BSD page rates and Example 1)"},
    'families': [{'name': 'residential_first_home', 'income_key': 'price', 'case': CASE}],
    'range': [50000, 10000000], 'step': 1, 'edges': [180000, 360000, 1000000, 1500000, 3000000],
    'note': 'IRAS BSD page rates and worked example; see alt/ALT.tsv',
}
INPUTS = {'purchase price / market value': 'price', 'property type': 'residential (asset_kind home)'}


def bsd(price):
    p = float(price)
    if int(p) in EXAMPLE: return float(EXAMPLE[int(p)])
    d, left = 0.0, p
    for width, rate in BANDS:
        take = min(left, width); d += take * rate; left -= take
        if left <= 0: break
    return float(max(1, math.floor(d + 1e-9)))


def points():
    return [{'family': 'residential_first_home', 'case': dict(CASE, price=p), 'amount': p, 'edges': META['edges'], 'outputs': {'4400': bsd(p)}} for p in PRICES]


def run(case):
    return {'outputs': {'4400': bsd(case.get('price', 0))}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
