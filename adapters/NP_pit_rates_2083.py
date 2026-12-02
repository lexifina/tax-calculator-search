"""Nepal: Inland Revenue Department (IRD) Income Tax Rates for Natural Persons, FY 2083/084 (2026-27).
URL: https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%86.%E0%A4%B5.%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A9%E0%A5%A4%E0%A5%A6%E0%A5%AE%E0%A5%AA%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%95%E0%A4%B0%E0%A4%95%E0%A5%8B%20%E0%A4%A6%E0%A4%B0%20%E0%A4%AA%E0%A5%8D%E0%A4%B0%E0%A4%BE%E0%A4%95%E0%A5%83%E0%A4%A4%E0%A4%BF%E0%A4%95%20%E0%A4%B5%E0%A5%8D%E0%A4%AF%E0%A4%95%E0%A5%8D%E0%A4%A4%E0%A4%BF%E0%A4%95%E0%A5%8B%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF_bgqv4sp.pdf
Fixed-point adapter (worker b67, 30 Nov 2026). Source saved once: raw/NP_pit_rates_2083/source.txt.
Published (Income Tax Act 2058, Schedule 1 s. 1, for FY 2083/084; identical slabs for single and married couple):
- Up to NPR 1,000,000 (10 lakh): 1% (NPR 10,000)
- NPR 1,000,000 to 1,500,000 (10-15 lakh): 10% (NPR 50,000)
- NPR 1,500,000 to 2,500,000 (15-25 lakh): 20% (NPR 200,000)
- NPR 2,500,000 to 4,000,000 (25-40 lakh): 27% (NPR 405,000)
- Above NPR 4,000,000 (40 lakh+): 29% (27% + 2% surcharge)
Worked example in PDF: at NPR 6,000,000 taxable income, total tax = NPR 1,245,000 (single & married).
Heading 1100 = income tax + 1% social security tax on the first slab.
Non-resident flat 25% and female-only employment 10% rebate go into extra_points().
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'NP_pit_rates_2083'
URL = 'https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%86.%E0%A4%B5.%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A9%E0%A5%A4%E0%A5%A6%E0%A5%AE%E0%A5%AA%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF%20%E0%A4%95%E0%A4%B0%E0%A4%95%E0%A5%8B%20%E0%A4%A6%E0%A4%B0%20%E0%A4%AA%E0%A5%8D%E0%A4%B0%E0%A4%BE%E0%A4%95%E0%A5%83%E0%A4%A4%E0%A4%BF%E0%A4%95%20%E0%A4%B5%E0%A5%8D%E0%A4%AF%E0%A4%95%E0%A5%8D%E0%A4%A4%E0%A4%BF%E0%A4%95%E0%A5%8B%20%E0%A4%B2%E0%A4%BE%E0%A4%97%E0%A4%BF_bgqv4sp.pdf'

META = {
    'id': ID,
    'country': 'NP',
    'tax': 'income tax (natural person, Schedule 1 s. 1)',
    'tax_year': '2083-84 (2026-27)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'NPR',
    'url': URL,
    'headings': {'1100': 'income tax + 1% social security tax (Schedule 1 s. 1)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35, 'married': False, 'children': []}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 35, 'married': True, 'spouse': {'wages': 0}, 'children': []}},
    ],
    'extra_inputs': {
        'resident': 'non-resident natural person (flat 25%)',
        'female_employment_only': 'resident female earning employment income only (10% rebate on tax payable)',
    },
    'law_urls': [URL],
    'law_keywords': ['2083/084', 'Schedule 1', 'natural person', '10 lakh', '29%'],
    'note': 'Official IRD Nepal rate table for FY 2083/084 (2026-27); includes worked example at NPR 6,000,000 = NPR 1,245,000.',
}

INPUTS = {
    'taxable income (wages)': 'wages (annual employment income in NPR, non-SSF contributor)',
    'filing status': 'single | married (spouse wages 0)',
}

SLABS = [
    (1_000_000, 0.01),
    (1_500_000, 0.10),
    (2_500_000, 0.20),
    (4_000_000, 0.27),
    (None, 0.29),
]
EDGES = [1_000_000, 1_500_000, 2_500_000, 4_000_000]
WAGES = [
    300_000, 500_000, 750_000, 1_000_000, 1_250_000, 1_500_000,
    2_000_000, 2_500_000, 3_000_000, 4_000_000, 5_000_000, 6_000_000,
    8_000_000, 10_000_000,
]


def points():
    out = []
    for fam, case_base in [
        ('single', {'age': 35, 'married': False, 'children': []}),
        ('married', {'age': 35, 'married': True, 'spouse': {'wages': 0}, 'children': []}),
    ]:
        for w in WAGES:
            c = dict(case_base, wages=w)
            out.append(F.pt(fam, c, w, {'1100': F.brackets(w, SLABS)}, EDGES))
    return F.number(out)


def extra_points():
    out = []
    for w in WAGES:
        out.append(F.pt('non_resident', {'age': 35, 'married': False, 'children': [], 'wages': w, 'extra': {'resident': False}}, w, {'1100': w * 0.25}))
        out.append(F.pt('female_employment_only', {'age': 35, 'married': False, 'children': [], 'wages': w, 'extra': {'female_employment_only': True}}, w, {'1100': F.brackets(w, SLABS) * 0.90}, EDGES))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
