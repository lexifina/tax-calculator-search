"""Somalia: Ministry of Finance 2025 Income Tax Handbook (Buugyaraha Sharciga Canshuurta Dakhliga, Nov 2025).
URL: https://mof.gov.so/sites/default/files/Publications/Buugyaraha%20Sharciga%20Canshuurta%20Dakhliga.pdf
Fixed-point adapter (b23, 30 Nov 2026). Source saved once: raw/SO_mof/source.txt.
Published (Income Tax Law 2025, Sec. X.3-4, XI.5-6, XIV, worked examples Tusaale 3-5):
- Resident PIT (annual): 0-1,200: 0%; >1,200-6,000: 6%; >6,000-18,000: 12%; >18,000: 18% (monthly: 0-100: 0%; >100-500: 6%; >500-1,500: 12%; >1,500: 18%).
- Resident under 18 (Sec. X.3 / XI.5): 20% flat.
- Capital Gains / GIA (Tusaale 3-5): total taxable income (wage + GIA) <= 18,000 taxed at PIT brackets; excess over 18,000 taxed at 15% on GIA portion and 18% on remaining excess.
- extra_points(): non-resident PIT 18% flat (Sec. X.2 / XI.4); trust 26% (Sec. XIII.2); presumptive tax max($37.5, 1.5% quarterly turnover, Tusaale 6)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SO_mof'
KEY = '1100:incomeTax'
META = {
    'id': ID, 'country': 'SO', 'tax': 'personal income tax and capital gains (2025 handbook)',
    'tax_year': '2025', 'model_year': 2025,
    'kind': 'pdf-example', 'access': 'pdf', 'case_kind': 'household', 'points': True, 'currency': 'USD',
    'url': 'https://mof.gov.so/sites/default/files/Publications/Buugyaraha%20Sharciga%20Canshuurta%20Dakhliga.pdf',
    'headings': {KEY: 'personal income tax and capital gains (PIT / GIA)'},
    'families': [
        {'name': 'resident_employee', 'income_key': 'wages', 'case': {'age': 35}},
        {'name': 'sole_proprietor', 'income_key': 'selfEmployment', 'case': {'age': 35}},
        {'name': 'resident_under18', 'income_key': 'wages', 'case': {'age': 17}},
        {'name': 'employee_with_cgt', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'extra_inputs': {
        'non_resident': 'non-resident PIT flat 18% (Sec. X.2 / XI.4)',
        'entity': 'trust flat 26% (Sec. XIII.2)',
        'presumptive': 'presumptive tax regime quarterly max($37.5, 1.5% turnover; Tusaale 6)',
    },
    'note': 'Published 2025 handbook brackets, under-18 20% rule, and Tusaale 3-5 worked examples.'
}
INPUTS = {'annual wages': 'wages', 'annual sole-proprietor profit': 'selfEmployment', 'age': 'age', 'capital gain': 'ext.disposals[0].gain'}
PIT = [(1200, 0.0), (6000, 0.06), (18000, 0.12), (None, 0.18)]
EDGES = [1200, 6000, 18000]
WAGES = [1000, 1200, 3000, 6000, 12000, 18000, 20000, 30000]
SE_PROFITS = [1200, 6000, 18000, 30000]
CGT_EXAMPLES = [
    (13000, 5000, 1728.0, 'Tusaale 3: 13k wages + 5k GIA = 18k -> PIT brackets = 1,728'),
    (15000, 5000, 2028.0, 'Tusaale 4: 15k wages + 5k GIA = 20k -> 1,728 + 2k*15% = 2,028'),
    (25000, 5000, 3738.0, 'Tusaale 5: 25k wages + 5k GIA = 30k -> 1,728 + 5k*15% + 7k*18% = 3,738'),
]


def points():
    out = []
    for w in WAGES:
        out.append(F.pt('resident_employee', {'wages': w, 'age': 35}, w, {KEY: F.brackets(w, PIT)}, EDGES))
    for se in SE_PROFITS:
        out.append(F.pt('sole_proprietor', {'selfEmployment': se, 'age': 35}, se, {KEY: F.brackets(se, PIT)}, EDGES))
    for w in (1200, 6000, 12000):
        out.append(F.pt('resident_under18', {'wages': w, 'age': 17}, w, {KEY: round(w * 0.20, 2)}, []))
    for w, g, total, note in CGT_EXAMPLES:
        out.append(F.pt('employee_with_cgt', {'wages': w, 'age': 35, 'ext': {'disposals': [{'gain': g}]}}, w + g, {KEY: total}, EDGES, note=note))
    return F.number(out)


def extra_points():
    out = [
        F.pt('non_resident_pit', {'wages': 12000, 'extra': {'non_resident': True}}, 12000, {KEY: 2160.0}, [], note='Sec X.2/XI.4: 18% flat'),
        F.pt('trust', {'profit': 10000, 'extra': {'entity': 'trust'}}, 10000, {KEY: 2600.0}, [], note='Sec XIII.2: 26% flat'),
        F.pt('presumptive_qtr', {'turnover': 200, 'extra': {'presumptive': True}}, 200, {KEY: 37.5}, [], note='Tusaale 6: max(37.5, 1.5%*200)=37.5'),
    ]
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
